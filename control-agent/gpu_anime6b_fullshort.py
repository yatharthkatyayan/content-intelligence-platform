"""One source119 Ryu full-Short Anime6B CUDA job, hard-limited and auto-stopped.

Source is immutable v5 final review; result is explicitly an experimental
candidate, not a final/promoted/publication artifact.
No WhisperX, arbitrary URLs, arbitrary file paths, local FFmpeg dependency,
or blank-check GPU runtime. Uses one compressed 68MB input MP4 and one output.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

NAME="source119-ryu-fight-enhanced-graded-clean-reaction-true-square-final-review-v5.mp4"
EXPECTED_SHA="d0629b491922472b61aab5da8b0d13e1a74ec1f43daeba1bce8e9b9ad593623b"
STATE_NAME="source119-ryu-anime6b-fullshort-20261014.json"
ARTIFACT_FOLDER="source119-ryu-anime6b-fullshort-20261014"
OUT_NAME="source119-ryu-anime6b-native-square-full-review-v6.mp4"
MODEL_SCRIPT="gpu-esrgan-anime6b-full-video.py"
TOTAL_APPROVED_INR=30.0
ALREADY_SPENT_INR=1.6316
MAX_ADDITIONAL_INR=25.0
MAX_HOURLY_RATE_INR=37.0
MAX_INFERENCE_SECONDS=1100
MAX_BILLABLE_WALL_SECONDS=1750


def log_state(path,data,stage):
    data["stage"]=stage
    data["updatedAt"]=time.time()
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(".partial")
    temp.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf8")
    os.replace(temp,path)


def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as fp:
        for chunk in iter(lambda:fp.read(1048576),b""):
            h.update(chunk)
    return h.hexdigest()


def status(api):
    fp=api.STATE_DB.parent/STATE_NAME
    if not fp.is_file():
        return {"status":"NOT_STARTED","paidGpuRunning":False}
    data=json.loads(fp.read_text(encoding="utf8"))
    return {k:v for k,v in data.items() if k not in ("sshKey","privateKey")}


def validate(args):
    node=str(args.get("nodeId") or "")
    if not re.fullmatch(r"[0-9a-fA-F-]{36}",node):
        raise ValueError("Explicit marketplace UUID required")
    if isinstance(args.get("maxBudgetInr"),bool) or float(args.get("maxBudgetInr") or 0)>MAX_ADDITIONAL_INR:
        raise ValueError("Additional experiment spending must not exceed INR25")
    if float(args.get("maxBudgetInr") or 0)<=0:
        raise ValueError("Need positive budget bound")
    if float(args.get("maxHourlyRateInr",MAX_HOURLY_RATE_INR))>MAX_HOURLY_RATE_INR:
        raise ValueError("Hourly rate too high")
    if args.get("sourceName",NAME)!=NAME:
        raise ValueError("Only immutable v5 source119 square Short is authorized")
    return node,float(args["maxBudgetInr"])


def remote_prep(api,instance,input_video,script,root,state,state_path):
    ssh,target=api.ssh_base_args(instance)
    scp,host=api.scp_base_args(instance)
    def cmd(remote,timeout=30):
        return api.run_local_command([*ssh,target,remote],timeout_seconds=timeout)
    checkpoint=cmd(
        "python -c 'import torch; assert torch.cuda.is_available(); "
        "x=torch.ones((32,32),device=\"cuda\"); torch.cuda.synchronize();"
        "print(\"TORCH_CUDA_OK\",torch.__version__)' "
        "&& command -v ffmpeg && command -v ffprobe "
        "&& ffmpeg -hide_banner -encoders 2>/dev/null | grep -q libx264 "
        "&& echo VIDEO_PIPELINE_OK",
        timeout=60,
    ).get("stdout","")
    if "TORCH_CUDA_OK" not in checkpoint or "VIDEO_PIPELINE_OK" not in checkpoint:
        raise RuntimeError("Prebuilt CUDA+FFmpeg+x264 video path unavailable; no pip/apt fallback")
    log_state(state_path,state,"GPU_VIDEO_TRANSFER")
    rem="/workspace/source119-ryu-anime6b-full"
    cmd(f"mkdir -p {rem}",25)
    upload=api.run_local_command(
        [*scp,str(script),str(input_video),f"{host}:{rem}/"],timeout_seconds=180,
    )
    if upload.get("returncode",0) not in (0,None):
        raise RuntimeError("SCP source upload failed")
    state["sourceUploaded"]=True
    log_state(state_path,state,"GPU_MODEL_AND_FULL_SHORT")
    remote_command=(
        f"timeout -k 8 1180 python -u {rem}/{MODEL_SCRIPT} "
        f"{rem}/{NAME} {rem}/{OUT_NAME} --mode full "
        f"--max-runtime-sec {MAX_INFERENCE_SECONDS} --tile 256"
    )
    output_log=root/"remote-anime6b.log"
    with output_log.open("wb") as dst:
        child=subprocess.Popen([*ssh,target,remote_command],stdout=dst,
                               stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,
                               start_new_session=True)
        start=time.monotonic()
        latest=time.monotonic()
        progress=0
        try:
            while child.poll() is None:
                now=time.monotonic()
                elapsed=now-start
                text=output_log.read_text(encoding="utf8",errors="replace")
                events=[int(v) for v in re.findall(r'ANIME6B_FRAME_PROGRESS \{[^\n]*"frames": (\d+)',text)]
                if events and max(events)>progress:
                    progress=max(events)
                    state["framesCompleted"]=progress
                    state["gpuProgressAt"]=time.time()
                    latest=now
                    log_state(state_path,state,"GPU_MODEL_AND_FULL_SHORT")
                if elapsed>100 and not any(word in text for word in ["ANIME6B_CUDA_MODEL_READY","ANIME6B_FRAME_PROGRESS"]):
                    raise TimeoutError("No real model load/frame activity in 100s")
                if elapsed>155 and progress==0:
                    raise TimeoutError("No completed GPU output frame in 155s")
                if progress>0 and now-latest>95:
                    raise TimeoutError("No new enhanced frames for 95s")
                if elapsed>MAX_INFERENCE_SECONDS+60:
                    raise TimeoutError("GPU full Short exceeded hard time limit")
                time.sleep(5)
            code=child.wait(timeout=5)
        except Exception:
            child.terminate()
            try:child.wait(timeout=6)
            except subprocess.TimeoutExpired:child.kill()
            raise
    tail=output_log.read_text(encoding="utf8",errors="replace")[-4500:]
    state["gpuLogTail"]=tail
    state["gpuExitCode"]=code
    log_state(state_path,state,"GPU_OUTPUT_READY")
    if code!=0 or "ANIME6B_COMPLETED" not in tail:
        raise RuntimeError("Anime6B full-Short inference failed / predicted cost too high: "+tail[-800:])
    completed=re.search(r'ANIME6B_COMPLETED \{[^\n]*"outputSha256": "([0-9a-f]{64})"',tail)
    # Strict log contains JSON object sorted keys: hash is recorded for review.
    if completed:
        state["remoteOutputSha256"]=completed.group(1)
    log_state(state_path,state,"DOWNLOADING_COMPRESSED_MOVIE")
    remote_source=f"{host}:{rem}/{OUT_NAME}"
    output_path=root/OUT_NAME
    try:
        api.run_local_command([*scp,remote_source,str(output_path)],timeout_seconds=175)
    except Exception:
        state["remoteMovieReady"]=True
        state["downloadStatus"]="FAILED_SAVED_ON_STOPPED_GPU_WORKSPACE"
        log_state(state_path,state,"REMOTE_DONE_DOWNLOAD_FAILED")
        return
    if not output_path.is_file() or output_path.stat().st_size<1_000_000:
        raise RuntimeError("Downloaded movie too small")
    state["outputSha256"]=sha(output_path)
    state["outputBytes"]=output_path.stat().st_size
    state["downloadStatus"]="COMPLETE"
    if state.get("remoteOutputSha256") and state["remoteOutputSha256"]!=state["outputSha256"]:
        raise RuntimeError("GPU movie hash mismatch after download")
    log_state(state_path,state,"LOCAL_VIDEO_SAVED_UNVERIFIED")


def trial(args,api):
    node,budget=validate(args)
    old=status(api)
    if old["status"] not in ("NOT_STARTED",):
        raise RuntimeError("Existing anime6B run exists; don't duplicate or overwrite its paid work")
    source=Path("/app/generated/videos")/NAME
    root=(api.CLOUD_ARTIFACT_ROOT/ARTIFACT_FOLDER).resolve()
    log_path=api.STATE_DB.parent/STATE_NAME
    record={
        "status":"STARTING","instanceId":None,"stopVerified":False,
        "sourceName":NAME,"outputName":OUT_NAME,
        "model":"RealESRGAN_x4plus_anime_6B",
        "maxAdditionalBudgetInr":budget,
        "totalExperimentCapInr":TOTAL_APPROVED_INR,
        "priorVerifiedCostInr":ALREADY_SPENT_INR,
        "maxHourlyRateInr":MAX_HOURLY_RATE_INR,
        "startedAt":time.time(),
    }
    root.mkdir(parents=True,exist_ok=True)
    log_state(log_path,record,"LOCAL_PREFLIGHT")
    instance_id=None
    try:
        if not source.is_file() or not source.stat().st_size>50_000_000:
            raise FileNotFoundError("Immutable v5 MP4 source missing")
        record["inputBytes"]=source.stat().st_size
        record["inputSha256"]=sha(source)
        if record["inputSha256"]!=EXPECTED_SHA:
            raise RuntimeError("Source content changed: refusing different MP4")
        script=api.REPO_MEDIA_WORKER_ROOT/MODEL_SCRIPT
        if not script.is_file():
            raise FileNotFoundError("GPU Anime6B movie script absent from mounted repo")
        inventory=api.execute_gridshare_action("gridshare.instances",{}).get("body") or []
        running=[i for i in inventory if str(i.get("status") or "").lower() in ("starting","provisioning","running","creating")]
        if running:
            raise RuntimeError("Another rented GPU is active; refuse duplicate")
        account=api.execute_gridshare_action("gridshare.account",{}).get("body") or {}
        record["balanceBeforeInr"]=float(account.get("balance_inr") or 0)
        if record["balanceBeforeInr"]<budget:
            raise RuntimeError("GridShare balance lower than capped new spend")
        log_state(log_path,record,"LAUNCHING_ONE_GPU")
        launched=api.execute_gridshare_action("gridshare.instance.launch",{
            "nodeId":node,"image":"gridshare/pytorch:latest",
            "diskGb":20,"exposedPorts":[],
            "label":"source119-ryu-anime6b-full-video",
            "minVramGb":10,"minSystemRamGb":12,
            "minReliabilityScore":3.0,
            "maxHourlyRateInr":MAX_HOURLY_RATE_INR,
        })
        body=launched.get("body") or {}
        instance_id=str(body.get("id") or body.get("instanceId") or "").strip()
        if launched.get("httpStatus",0)>=400 or not instance_id:
            raise RuntimeError("GPU provisioning refused or returned no instance ID")
        record["instanceId"]=instance_id
        log_state(log_path,record,"PROVISIONING")
        instance=api.wait_for_gridshare_running(instance_id,max_wait_seconds=100)
        remote_prep(api,instance,source,script,root,record,log_path)
        record["status"]="REMOTE_DONE" if record.get("downloadStatus")!="COMPLETE" else "LOCAL_CANDIDATE_UNVERIFIED"
    except Exception as error:
        record["status"]="FAILED"
        record["errorType"]=type(error).__name__
        record["error"]=str(error)[-900:]
    finally:
        if instance_id:
            try:
                resp=api.stop_gridshare_instance_with_retries(instance_id,max_attempts=4)
                record["stopAttempted"]=True
                record["stopHttpStatus"]=resp.get("httpStatus")
                provider=api.gridshare_instance_body(instance_id)
                record["providerStatus"]=provider.get("status")
                record["providerActualCostInr"]=provider.get("total_cost_inr")
                record["stopVerified"]=str(provider.get("status") or "").lower() in ("stopped","terminated","error","failed")
                if not record["stopVerified"]:
                    record["status"]="STOP_UNCONFIRMED"
            except Exception as exc:
                record["status"]="STOP_UNCONFIRMED"
                record["stopError"]=str(exc)[-400:]
        record["finishedAt"]=time.time()
        record["elapsedSeconds"]=round(record["finishedAt"]-record["startedAt"],2)
        record["costUpperBoundInr"]=round(record["elapsedSeconds"]*MAX_HOURLY_RATE_INR/3600,3)
        log_state(log_path,record,record.get("stage","TERMINAL"))
    if record["status"]=="LOCAL_CANDIDATE_UNVERIFIED" and record["stopVerified"]:
        out=root/OUT_NAME
        shared=Path("/app/finish-benchmarks")/ARTIFACT_FOLDER
        shared.mkdir(parents=True,exist_ok=True)
        target=shared/OUT_NAME
        tmp=target.with_suffix(".partial.mp4")
        shutil.copyfile(out,tmp)
        if sha(tmp)!=record["outputSha256"]:
            tmp.unlink(missing_ok=True)
            record["status"]="LOCAL_EXPORT_HASH_MISMATCH"
        else:
            os.replace(tmp,target)
            record["localReviewArtifact"]=f"{ARTIFACT_FOLDER}/{OUT_NAME}"
            record["status"]="REVIEW_MP4_READY_QA_PENDING"
        log_state(log_path,record,"LOCAL_EXPORT_READY")
    return {"httpStatus":200,"body":record}
