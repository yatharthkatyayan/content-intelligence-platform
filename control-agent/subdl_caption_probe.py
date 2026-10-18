"""Bounded read-only inspection of public SubDL English dub caption archives.

Never extracts to disk and never treats a web subtitle as authoritative source audio.
"""
from __future__ import annotations

import hashlib
import io
import re
import zipfile
from pathlib import PurePosixPath
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

MAX_ARCHIVE_BYTES = 8 * 1024 * 1024
MAX_ENTRY_BYTES = 256 * 1024
MAX_ENTRIES = 150
SUBDL_PATH = re.compile(r"^/subtitle/[0-9]+-[0-9]+$")
RELEASE_ID = re.compile(r"^[0-9]+-[0-9]+$")
CAPTION_EXTENSIONS = {".srt", ".vtt", ".ass"}


class _RestrictedRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urlparse(newurl)
        if (parsed.scheme != "https" or parsed.hostname != "dl.subdl.com"
                or parsed.port not in (None, 443)
                or not SUBDL_PATH.fullmatch(parsed.path)):
            raise ValueError("Subtitle redirect host/path not allowlisted")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def inspect_subdl_cc_archive(args: dict) -> dict:
    """Download ONLY an explicitly identified public SubDL archive and inspect one episode.

    Bounds archive size, entry count, inflated entry size and redirects. No filesystem write.
    Results are evidence candidates, never automatic corrections / Spring READY.
    """
    release_id = args.get("releaseId")
    if not isinstance(release_id, str) or not RELEASE_ID.fullmatch(release_id):
        raise ValueError("releaseId must be a numeric SubDL subtitle id pair")
    episode = args.get("episodeNumber")
    if type(episode) is not int or episode < 1 or episode > 99:
        raise ValueError("episodeNumber must be an integer 1..99")
    season = args.get("seasonNumber", 2)
    if type(season) is not int or season < 1 or season > 99:
        raise ValueError("seasonNumber must be an integer 1..99")
    max_chars = args.get("maxChars", 60000)
    if type(max_chars) is not int or max_chars < 1000 or max_chars > 100000:
        raise ValueError("maxChars must be an integer 1000..100000")

    url = "https://dl.subdl.com/subtitle/" + release_id
    request = Request(url, headers={
        "User-Agent": "Mozilla/5.0 (compatible; ContentPlatformSubtitles/1.0)",
        "Referer": "https://subdl.com/",
        "Accept": "application/zip,application/octet-stream",
    })
    opener = build_opener(_RestrictedRedirects())
    try:
        with opener.open(request, timeout=25) as response:
            final = urlparse(response.geturl())
            if final.scheme != "https" or final.hostname != "dl.subdl.com":
                raise ValueError("Subtitle response outside allowlisted host")
            advertised = response.headers.get("Content-Length")
            if advertised and int(advertised) > MAX_ARCHIVE_BYTES:
                raise ValueError("Subtitle archive is over the maximum download size")
            payload = response.read(MAX_ARCHIVE_BYTES + 1)
    except (HTTPError, URLError, TimeoutError, OSError) as error:
        raise RuntimeError("Subtitle archive fetch failed: " + type(error).__name__) from error

    if len(payload) > MAX_ARCHIVE_BYTES or not zipfile.is_zipfile(io.BytesIO(payload)):
        raise ValueError("Public subtitle response is oversized or not a readable ZIP")
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        infos = [x for x in archive.infolist() if not x.is_dir()]
        if len(infos) > MAX_ENTRIES:
            raise ValueError("Subtitle archive contains too many entries")
        choices = []
        for info in infos:
            name = info.filename.replace("\\", "/")
            basename = PurePosixPath(name).name
            if (PurePosixPath(basename).suffix.lower() not in CAPTION_EXTENSIONS
                    or info.file_size > MAX_ENTRY_BYTES or info.file_size == 0
                    or info.flag_bits & 1 or info.compress_size == 0):
                continue
            if info.file_size > 150 * info.compress_size:
                continue
            choices.append((basename, info))
        filenames = [x[0] for x in choices]
        ep_tokens = [
            re.compile(rf"(?<![a-z0-9])s{season:02d}[._ -]?e{episode:02d}(?![0-9])", re.I),
            re.compile(rf"(?<![a-z0-9]){season}x{episode:02d}(?![0-9])", re.I),
        ]
        # Official JJK season 2 global numbering runs E25-E47.
        if season == 2:
            ep_tokens.append(re.compile(rf"(?<![a-z0-9])(?:e|episode)[._ -]?{episode+24:02d}(?![0-9])", re.I))
        matches = [(name, info) for name, info in choices
                   if any(pattern.search(name) for pattern in ep_tokens)]
        if len(matches) != 1:
            return {"status": "EPISODE_FILE_NOT_UNIQUELY_IDENTIFIED",
                    "releaseId": release_id,
                    "seasonNumber": season, "episodeNumber": episode,
                    "archiveSha256": hashlib.sha256(payload).hexdigest(),
                    "matchingCount": len(matches), "candidateFiles": filenames[:MAX_ENTRIES],
                    "automaticLexicalApproval": False}
        name, info = matches[0]
        body = archive.read(info)
        if len(body) != info.file_size:
            raise ValueError("Subtitle ZIP entry size mismatch")
        try:
            text = body.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = body.decode("cp1252", errors="replace")
        return {"status": "UNVERIFIED_DUB_CAPTION_CANDIDATE_READ",
                "releaseId": release_id,
                "seasonNumber": season, "episodeNumber": episode,
                "archiveSha256": hashlib.sha256(payload).hexdigest(),
                "entrySha256": hashlib.sha256(body).hexdigest(),
                "entryFilename": name, "entryByteCount": len(body),
                "candidateFiles": filenames[:MAX_ENTRIES],
                "text": text[:max_chars], "textTruncated": len(text) > max_chars,
                "automaticLexicalApproval": False,
                "warning": "Validate original dub language/version and timing against cached source word context before P03 lexical decisions; no raw WhisperX clock replacement."}
