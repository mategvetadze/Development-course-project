"""Isolated stdin/stdout document parser. Never writes uploads or opens URLs."""
import io
import json
import sys
import zipfile


def windows_memory_limit():
    import ctypes
    from ctypes import wintypes

    class Basic(ctypes.Structure):
        _fields_ = [("process_time", ctypes.c_longlong), ("job_time", ctypes.c_longlong), ("flags", wintypes.DWORD),
            ("min_ws", ctypes.c_size_t), ("max_ws", ctypes.c_size_t), ("active", wintypes.DWORD),
            ("affinity", ctypes.c_size_t), ("priority", wintypes.DWORD), ("scheduling", wintypes.DWORD)]

    class Limits(ctypes.Structure):
        _fields_ = [("basic", Basic), ("io", ctypes.c_ulonglong * 6), ("process_memory", ctypes.c_size_t),
            ("job_memory", ctypes.c_size_t), ("peak_process", ctypes.c_size_t), ("peak_job", ctypes.c_size_t)]

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.restype = wintypes.HANDLE
    kernel.CreateJobObjectW.argtypes = [ctypes.c_void_p,wintypes.LPCWSTR]
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.SetInformationJobObject.argtypes = [wintypes.HANDLE,ctypes.c_int,ctypes.c_void_p,wintypes.DWORD]
    kernel.AssignProcessToJobObject.argtypes = [wintypes.HANDLE,wintypes.HANDLE]
    job = kernel.CreateJobObjectW(None,None)
    limits = Limits()
    limits.basic.flags = 0x100  # JOB_OBJECT_LIMIT_PROCESS_MEMORY
    limits.process_memory = 384 * 1024 * 1024
    if not job or not kernel.SetInformationJobObject(job,9,ctypes.byref(limits),ctypes.sizeof(limits)) or not kernel.AssignProcessToJobObject(job,kernel.GetCurrentProcess()):
        raise ValueError("resource_isolation_unavailable")
    # Handle intentionally remains open for this short-lived parser process.


def extract(raw, kind):
    if kind == "pdf":
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(raw), strict=True)
        if reader.is_encrypted:
            raise ValueError("encrypted_document")
        root = reader.trailer["/Root"]
        names = root.get("/Names", {})
        if hasattr(names,"get_object"):
            names = names.get_object()
        if any(key in root for key in ("/OpenAction", "/AA")) or any(key in names for key in ("/JavaScript", "/EmbeddedFiles")):
            raise ValueError("active_content")
        if not 1 <= len(reader.pages) <= 30:
            raise ValueError("page_limit")
        parts = []
        for page in reader.pages:
            contents = page.get_contents()
            if contents and len(contents.get_data()) > 2_000_000:
                raise ValueError("page_content_limit")
            parts.append(page.extract_text() or "")
            if sum(map(len, parts)) > 30000:
                raise ValueError("text_limit")
        text = "\n".join(parts)
    else:
        from defusedxml.ElementTree import fromstring
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            entries = archive.infolist()
            if len(entries) > 200 or sum(entry.file_size for entry in entries) > 20_000_000:
                raise ValueError("archive_limit")
            if any(entry.flag_bits & 1 or entry.file_size > 5_000_000 or entry.file_size > max(1, entry.compress_size) * 100 for entry in entries):
                raise ValueError("archive_limit")
            names = [entry.filename for entry in entries]
            if len(names) != len(set(names)) or "word/document.xml" not in names or "[Content_Types].xml" not in names:
                raise ValueError("invalid_docx")
            if any("vbaproject" in name.lower() or name.startswith("word/embeddings/") for name in names):
                raise ValueError("active_content")
            # Do not follow relationships, include images, or extract any paths.
            document = fromstring(archive.read("word/document.xml"))
            text = "\n".join("".join(p.itertext()) for p in document.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"))
    text = "".join(ch for ch in text if ch in "\n\t" or ord(ch) >= 32).strip()
    if len(text) < 40 or sum(ch.isalpha() for ch in text) < 25:
        raise ValueError("no_reliable_text_or_ocr_required")
    if len(text) > 30000:
        raise ValueError("text_limit")
    return text


def main():
    try:
        # On production Linux, limit address space and CPU before importing parsers.
        if sys.platform != "win32":
            import resource
            resource.setrlimit(resource.RLIMIT_AS, (384 * 1024 * 1024, 384 * 1024 * 1024))
            resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
        else:
            windows_memory_limit()
        raw = sys.stdin.buffer.read(5242881)
        if not raw or len(raw) > 5242880:
            raise ValueError("size_limit")
        result = {"text": extract(raw, sys.argv[1])}
    except Exception as error:
        category = str(error) if isinstance(error, ValueError) and str(error) in {
            "encrypted_document", "page_limit", "page_content_limit", "text_limit", "archive_limit",
            "invalid_docx", "active_content", "no_reliable_text_or_ocr_required", "size_limit", "resource_isolation_unavailable"} else "document_parse_failed"
        result = {"error": category}
    sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False).encode("utf-8"))


if __name__ == "__main__":
    main()
