import io
from app import app

c = app.test_client()
for key in ("database", "memory", "api"):
    assert c.post(f"/sample/{key}").status_code == 302
    for p in ("/dashboard", "/analysis", "/investigation", "/reports"):
        assert c.get(p).status_code == 200, p

c.post("/upload", data={"log": (io.BytesIO(b"INFO a\nWARN b\nERROR c\nCRITICAL d\n"), "t.log")})
html = c.get("/dashboard").text
assert "<b>4</b>" in html and "50.0%" in html
c.post("/investigation", data={"response": "## Incident title\nDB down\n## Summary\n<script>x</script>"})
assert "<script>x" not in c.get("/reports").text
assert "DB down" in c.get("/reports/download/md").text
assert c.get("/reports/download/txt").status_code == 200
for name, body in (("a.exe", b"x"), ("a.log", b""), ("a.log", b"\x00")):
    r = c.post("/upload", data={"log": (io.BytesIO(body), name)})
    assert r.headers["Location"] == "/"
print("All tests passed")
