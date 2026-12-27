import os, zipfile
here = os.path.dirname(os.path.abspath(__file__))
with zipfile.ZipFile(os.path.join(here, "..", "private-msg.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for n in ["app.py", "index.html", "requirements.txt", "run.bat", "README.md", "build.py"]:
        z.write(os.path.join(here, n), "private-msg/" + n)
print("Built private-msg.zip")
