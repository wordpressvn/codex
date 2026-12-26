"""Small, offline standard-library checks for the bootstrap itself."""
import hashlib, io, json, tarfile, tempfile, unittest
from pathlib import Path
import installer
class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.path=Path(self.t.name)
    def tearDown(self): self.t.cleanup()
    def fixture(self):
        groups={}
        for group in installer.ORDER:
            payload=io.BytesIO()
            with tarfile.open(fileobj=payload,mode='w:gz') as tar:
                data=b'fixture';info=tarfile.TarInfo(group+'/example.txt');info.size=len(data);tar.addfile(info,io.BytesIO(data))
            b=payload.getvalue();pieces=[b[:len(b)//2],b[len(b)//2:]]
            parts=[]
            for i,piece in enumerate(pieces):
                name=f'{group}.part-{i:02}';(self.path/name).write_bytes(piece)
                parts.append({'filename':name,'size_bytes':len(piece),'sha256':hashlib.sha256(piece).hexdigest()})
            groups[group]={'parts':parts,'size_bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
        return groups
    def test_verify_and_extract(self):
        m=self.fixture();installer.verify(self.path,m);out=self.path/'install';out.mkdir()
        for group in installer.ORDER: installer.extract(self.path,m[group],out)
        for group in installer.ORDER: self.assertEqual((out/group/'example.txt').read_bytes(),b'fixture')
    def test_missing(self):
        m=self.fixture();(self.path/m['core']['parts'][0]['filename']).unlink()
        with self.assertRaisesRegex(RuntimeError,'Missing backup'): installer.verify(self.path,m)
    def test_size(self):
        m=self.fixture();(self.path/m['core']['parts'][0]['filename']).write_bytes(b'x')
        with self.assertRaisesRegex(RuntimeError,'Wrong size'): installer.verify(self.path,m)
    def test_digest(self):
        m=self.fixture();p=self.path/m['core']['parts'][0]['filename'];p.write_bytes(b'x'*p.stat().st_size)
        with self.assertRaisesRegex(RuntimeError,'SHA-256 mismatch'): installer.verify(self.path,m)
    def test_combined_digest(self):
        m=self.fixture();m['core']['sha256']='0'*64
        with self.assertRaisesRegex(RuntimeError,'Combined archive mismatch'): installer.verify(self.path,m)
    def test_render_wrapper(self):
        root=self.path/'installed';app=root/installer.APP;app.mkdir(parents=True)
        story=self.path/'story.json';story.write_text('{}')
        script=app/'run-production.sh'
        script.write_text("""#!/bin/sh
echo diagnostic log
printf '{"scene_cache":{"hits":1},"total_frames":150}' > "$3/report.json"
""")
        script.chmod(0o755)
        out=self.path/'output'
        installer.render(root,story,out,self.path/'cache')
        self.assertTrue((out/'run.log').is_file())
        with self.assertRaisesRegex(RuntimeError,'Output already exists'): installer.render(root,story,out,self.path/'cache')
if __name__=='__main__': unittest.main()
