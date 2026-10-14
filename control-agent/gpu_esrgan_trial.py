"""All-in-one bounded paid GPU ESRGAN trial with autonomous stop-in-finally.

Unlike the existing WhisperX GPU bootstrap, NEVER installs torch/WhisperX.
Uses a provider's *prebuilt* CUDA torch runtime or immediately stops.
This module is available only via the allowlisted gridshare.esrgan-trial action.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import time
from pathlib import Path

SOURCE_NAME = "source119-ryu-fight-enhanced-graded-clean-reaction-true-square-final-review-v5.mp4"
TEST_TIMESTAMPS = {"punch": 37.4, "smile": 67.5}
CLOUD_JOB_ID = "source119-ryu-esrgan-cuda-20261014"
MAX_RATE_INR = 20.0
MAX_SPEND_INR = 30.0
MAX_TOTAL_SECONDS = 480
MODEL_SCRIPT = "gpu-esrgan-infer.py"


def validate_args(args: dict) -> tuple[str, float]:
    node = str(args.get("nodeId") or "").strip()
    if not node or any(x in node for x in ("..", "/", "\\", " ")):
        raise ValueError("Explicit safe GridShare nodeId required")
    if isinstance(args.get("maxBudgetInr"), bool):
        raise ValueError("Invalid budget")
    budget = float(args.get("maxBudgetInr", 0))
    if not 0 < budget <= MAX_SPEND_INR:
        raise ValueError("Budget must be positive and <= user-approved INR 30")
    if float(args.get("maxHourlyRateInr", MAX_RATE_INR)) > MAX_RATE_INR:
        raise ValueError("Hourly rate exceeds INR 20 test guard")
    if args.get("sourceName", SOURCE_NAME) != SOURCE_NAME:
        raise ValueError("Only immutable Ryu source119 v5 is allowed")
    return node, budget


def _persist(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(temp, path)


def read_status(api):
    path = api.STATE_DB.parent / (CLOUD_JOB_ID + ".json")
    if not path.is_file():
        return {"status": "NOT_STARTED"}
    state = json.loads(path.read_text(encoding="utf-8"))
    state.pop("previewsBase64", None)
    state.pop("previewJpegs", None)
    return state


def _stage(path, state, stage):
    state["stage"] = stage
    state["stageAtEpoch"] = time.time()
    _persist(path, state)


def _exec(api, command, timeout):
    return api.run_local_command(command, timeout_seconds=timeout)


def _sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1<<20), b""):
            h.update(part)
    return h.hexdigest()


def _prepare_inputs(api, output_root: Path) -> dict:
    source = Path("/app/generated/videos") / SOURCE_NAME
    if not source.is_file() or source.stat().st_size < 100_000:
        raise FileNotFoundError("Immutable v5 file not found on read-only /app/generated mount")
    inputs = output_root / "inputs"
    inputs.mkdir(parents=True, exist_ok=True)
    response=api.endpoint_request(
        api.HttpCall(
            "POST",
            api.MEDIA_WORKER_BASE_URL + "/api/v1/media/ryu-esrgan-gpu-inputs",
        ),
        timeout_seconds=80,
    )
    if response.get("httpStatus") != 200:
        raise RuntimeError("Local media worker did not prepare native Ryu samples")
    remote=response.get("body") or {}
    if remote.get("status") != "READY":
        raise RuntimeError("Native Ryu source frame exporter reported not ready")
    shared=Path("/app/generated/finish-benchmarks/esrgan-gpu-inputs")
    for label in TEST_TIMESTAMPS:
        src=shared / f"{label}.ppm"
        dest=inputs / src.name
        if not src.is_file():
            raise FileNotFoundError(f"Worker-generated Ryu PPM missing: {src.name}")
        shutil.copyfile(src, dest)
        with dest.open("rb") as handle:
            magic=handle.read(30)
        if not magic.startswith(b"P6\n1080 1080\n255\n"):
            raise ValueError("Source frame was not native RGB 1080-square")
        if dest.stat().st_size < 1080*1080*3:
            raise ValueError("Truncated native PPM frame")
    return {
        "sourcePath": str(source),
        "sourceSha256": _sha(source),
        "inputFrames": {key: {"sha256": _sha(inputs / f"{key}.ppm")} for key in TEST_TIMESTAMPS},
    }


def _run_remote_bounded(api, instance, root, path, state):
    ssh, target = api.ssh_base_args(instance)
    scp, scp_target = api.scp_base_args(instance)
    def call(remote, timeout=35):
        return _exec(api, [*ssh, target, remote], timeout)
    # No 25min WhisperX/pip bootstrap! Prebuilt torch or immediate fail.
    _stage(path, state, "PREBUILT_CUDA_CHECK")
    smoke = call(
        "python -c 'import torch; "
        "assert torch.cuda.is_available(); "
        "x=torch.ones((128,128),device=\"cuda\"); "
        "torch.cuda.synchronize(); "
        "print(\"CUDA_OK\",torch.__version__,torch.cuda.get_device_name(0))'",
        65,
    )
    if "CUDA_OK" not in smoke.get("stdout", ""):
        raise RuntimeError("Prebuilt CUDA environment did not pass compute smoke")
    state["cudaSmoke"] = smoke["stdout"][-700:]
    _persist(path, state)
    remote_root = "/workspace/ryu-esrgan-quickbench"
    call(f"mkdir -p {remote_root}/inputs {remote_root}/outputs {remote_root}/models", 25)
    _stage(path, state, "UPLOAD_TWO_FRAMES")
    script = api.REPO_MEDIA_WORKER_ROOT / MODEL_SCRIPT
    if not script.is_file():
        raise FileNotFoundError("GPU inference source script is absent from mounted repo")
    _exec(api, [
        *scp, str(script),
        str(root / "inputs" / "punch.ppm"),
        str(root / "inputs" / "smile.ppm"),
        f"{scp_target}:{remote_root}/",
    ], 60)
    # scp puts images in root, move within work folder.
    call(f"mv {remote_root}/punch.ppm {remote_root}/smile.ppm {remote_root}/inputs/", 20)
    _stage(path, state, "GPU_INFERENCE")
    logfile = root / "remote-inference.log"
    remote_command = (
        "timeout -k 8s 165s python -u "
        + shlex.quote(remote_root + "/" + MODEL_SCRIPT)
        + " " + shlex.quote(remote_root + "/inputs")
        + " " + shlex.quote(remote_root + "/outputs")
        + " " + shlex.quote(remote_root + "/models")
    )
    with logfile.open("wb") as stream:
        process = subprocess.Popen([*ssh, target, remote_command],
                                   stdout=stream, stderr=subprocess.STDOUT,
                                   stdin=subprocess.DEVNULL, start_new_session=True)
        start = time.monotonic()
        last_check = -1
        last_frame_count = 0
        last_frame_at = start
        try:
            while process.poll() is None:
                duration = time.monotonic() - start
                logs = logfile.read_text(encoding="utf-8", errors="replace")
                frame_count = logs.count("FRAME_DONE name=")
                if frame_count > last_frame_count:
                    last_frame_count, last_frame_at = frame_count, time.monotonic()
                    state["framesCompleted"] = frame_count
                    _persist(path, state)
                # Explicit progress/stop policy: no fabricated "GPU busy" based only
                # on bootstrap or a model download. Demand real CUDA computation.
                if duration > 65 and "GPU_COMPUTE_SMOKE_OK" not in logs:
                    raise TimeoutError("No CUDA compute milestone after 65 seconds")
                if duration > 120 and frame_count == 0:
                    raise TimeoutError("GPU stuck before first inference artifact")
                if frame_count and time.monotonic() - last_frame_at > 65:
                    raise TimeoutError("GPU inference stopped producing frames")
                if duration > 170:
                    raise TimeoutError("GPU benchmark exceeded 170s hard timeout")
                if duration >= 12 and (last_check < 0 or duration - last_check >= 20):
                    last_check = duration
                    try:
                        observation = call(
                            "nvidia-smi --query-gpu=utilization.gpu,memory.used "
                            "--format=csv,noheader,nounits", 15
                        )
                        state["gpuProbe"] = observation.get("stdout", "").strip()[:200]
                        _persist(path, state)
                    except Exception as error:
                        state["gpuProbeError"] = str(error)[:300]
                        _persist(path, state)
                time.sleep(4)
            code = process.wait(timeout=3)
        except Exception:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
            raise
    state["gpuLogTail"] = logfile.read_text(encoding="utf-8", errors="replace")[-4500:]
    if code or "COMPLETED elapsedSeconds=" not in state["gpuLogTail"]:
        raise RuntimeError(f"Remote ESRGAN GPU inference failed code={code}: {state['gpuLogTail'][-1000:]}")
    if state["gpuLogTail"].count("FRAME_DONE name=") != 2:
        raise RuntimeError("Model did not finish both frames")
    _stage(path, state, "DOWNLOAD_GPU_OUTPUTS")
    outputs = root / "outputs"
    outputs.mkdir(parents=True, exist_ok=True)
    for name in TEST_TIMESTAMPS:
        _exec(api, [
            *scp, f"{scp_target}:{remote_root}/outputs/{name}.ppm",
            str(outputs / f"{name}.ppm"),
        ], 45)
        if (outputs / f"{name}.ppm").stat().st_size < 3_000_000:
            raise RuntimeError("GPU result output unexpectedly small")
    state["outputs"] = {
        name: {"sha256": _sha(outputs / f"{name}.ppm"),
               "bytes": (outputs / f"{name}.ppm").stat().st_size}
        for name in TEST_TIMESTAMPS
    }
    _persist(path, state)


def _previews(api, root):
    result={}
    for label in TEST_TIMESTAMPS:
        output=root / f"{label}-side-by-side.jpg"
        _exec(api, [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(root / "inputs" / f"{label}.ppm"),
            "-i", str(root / "outputs" / f"{label}.ppm"),
            "-filter_complex", "[0:v]scale=540:540[a];[1:v]scale=540:540[b];[a][b]hstack=inputs=2[v]",
            "-map", "[v]", "-frames:v", "1", "-q:v", "8",
            str(output),
        ], 35)
        if output.stat().st_size > 130_000:
            raise RuntimeError("Unexpectedly large benchmark comparison JPEG")
        result[label] = {
            "file": str(output),
            "sha256": _sha(output),
            "base64Jpeg": base64.b64encode(output.read_bytes()).decode("ascii"),
        }
    return result


def run_trial(args, api):
    node, cap = validate_args(args)
    root=(api.CLOUD_ARTIFACT_ROOT / CLOUD_JOB_ID).resolve()
    root.mkdir(parents=True, exist_ok=True)
    state_path=api.STATE_DB.parent / (CLOUD_JOB_ID + ".json")
    prior=read_status(api)
    if prior.get("instanceId") and not prior.get("stopVerified"):
        raise RuntimeError("Previous GPU trial not verified stopped; reconcile before new launch")
    state={"status":"PREFLIGHT", "startedAtEpoch":time.time(),
           "maxBudgetInr":cap, "maxHourlyRateInr":MAX_RATE_INR,
           "nodeId":node, "instanceId":None, "stopVerified":False}
    _persist(state_path, state)
    instance_id=None
    try:
        _stage(state_path, state, "LOCAL_SOURCE_PREFLIGHT")
        local=_prepare_inputs(api, root)
        state.update(local)
        _persist(state_path, state)
        account=api.execute_gridshare_action("gridshare.account",{}).get("body") or {}
        balance=float(account.get("balance_inr") or 0)
        if balance < cap:
            raise RuntimeError("GridShare account balance below approved test budget")
        state["balanceBeforeInr"]=balance
        _stage(state_path,state,"RENTAL_LAUNCH")
        result=api.execute_gridshare_action("gridshare.instance.launch",{
            "nodeId":node, "image":"gridshare/pytorch:latest",
            "diskGb":20, "exposedPorts":[],
            "label":"source119-esrgan-bounded-cuda",
            "minVramGb":8, "minSystemRamGb":12,
            "minReliabilityScore":3.0,
            "maxHourlyRateInr":MAX_RATE_INR,
        })
        body=result.get("body") or {}
        instance_id=str(body.get("id") or body.get("instanceId") or "")
        if result.get("httpStatus",0)>=400:
            if instance_id:
                state["instanceId"]=instance_id
            raise RuntimeError("Rental launch rejected by strict resource/rate checks: "+str(body.get("status")))
        if not instance_id:
            raise RuntimeError("Provider launch response omitted instance id")
        state["instanceId"]=instance_id
        _stage(state_path,state,"PROVISIONING")
        instance=api.wait_for_gridshare_running(instance_id,max_wait_seconds=110)
        state["gpuModel"]=((body.get("selection") or {}).get("preferredGpu") or "")
        _run_remote_bounded(api,instance,root,state_path,state)
        state["status"]="GPU_OUTPUTS_READY"
        _persist(state_path,state)
    except Exception as error:
        state["status"]="FAILED"
        state["errorType"]=type(error).__name__
        state["error"]=str(error)[-1400:]
    finally:
        if instance_id:
            try:
                stopped_response=api.stop_gridshare_instance_with_retries(
                    instance_id,max_attempts=4
                )
                state["stopAttempted"]=True
                state["stopHttpStatus"]=stopped_response.get("httpStatus")
                state["stopVerified"]=state["stopHttpStatus"] in (200,202,204)
                # Providers sometimes remove a deleted instance from GET
                # immediately, so 404 following successful DELETE is safe.
                try:
                    stopped=api.gridshare_instance_body(instance_id)
                    state["instanceStatusAfterStop"]=str(stopped.get("status") or "")
                    state["stopVerified"]=state["instanceStatusAfterStop"].lower() in {
                        "stopped","terminated","error","failed"
                    }
                except Exception as verify_error:
                    state["stopReadbackError"]=str(verify_error)[-300:]
                    if "404" not in str(verify_error):
                        state["stopVerified"]=False
                if not state["stopVerified"]:
                    state["status"]="STOP_UNCONFIRMED"
            except Exception as error:
                state["stopVerified"]=False
                state["stopError"]=str(error)[-700:]
                state["status"]="STOP_UNCONFIRMED"
        state["elapsedSeconds"]=round(time.time()-state["startedAtEpoch"],3)
        state["maxEstimatedCostInr"]=round(MAX_RATE_INR*state["elapsedSeconds"]/3600,3)
        state["finishedAtEpoch"]=time.time()
        _persist(state_path,state)
    # NEVER do image postprocessing while any GPU rental is still active.
    if state["status"]=="GPU_OUTPUTS_READY" and state["stopVerified"]:
        try:
            state["previewJpegs"]=_previews(api,root)
            state["status"]="COMPLETED"
        except Exception as error:
            state["status"]="OUTPUTS_SAVED_PREVIEW_FAILED"
            state["previewError"]=str(error)[:600]
    _persist(state_path,state)
    return {"httpStatus":200,"body":state}
