import hashlib,sys,tarfile,tempfile,pathlib
parts={'remotion-v4-system-tools.tar.gz.part-00': 'fe15f3e6bfe1ddc0bc1577fb3b886e4b2c75c2083f9087c2e189b528300feb2d', 'remotion-v4-system-tools.tar.gz.part-01': '3e75ab860401951763224577e555a6fcdb886c3818509c36f53f86bce817ddbc', 'remotion-v4-core.tar.gz.part-00': '49d7d5a5d26abff91ad54851489a12337719643478b538d94c70943c0a0cf713', 'remotion-v4-core.tar.gz.part-01': '7a0c7a177c08c8ef4acbc5aa6a30347a3b03fdde5a4ce195ab6cf64bfd580d3b', 'remotion-v4-python.tar.gz.part-00': 'ef0ffcb2cf5fa3d3aaadf2fc6a87db4ecd167fe4cd1155fd98817fab22bd3399', 'remotion-v4-python.tar.gz.part-01': 'ea5290d75c38a7566718387b435019aaba598e7b3b0b3d2f0d72a5f8593dfa6a', 'remotion-v4-voice-model.tar.gz.part-00': 'c75ca0a053de7c5d3637489c666d750782f42095517d3cecdde83edb695e4aa3', 'remotion-v4-voice-model.tar.gz.part-01': 'd33092c0f9c023b8f00f54a95d80f44dd74ad5b2004a52a082d1f4ef26d23144', 'remotion-v4-whisper-small.tar.gz.part-00': '78d3955199d14ea9578cdcd8ab89e2bf9ab63caa605ba7d281959dba34a13ba3', 'remotion-v4-whisper-small.tar.gz.part-01': 'eb4909ba0f85b14480f7ac9cb2fa7d1fcc3eaf29da2bb1bc30bd17b41c9c183f', 'remotion-v4-whisper-small.tar.gz.part-02': '234bc75a7274896645326ce2ba13ca295a554fcad873261d572628facf55fb35'}
root=pathlib.Path(sys.argv[1])
for name,digest in parts.items():
 with (root/name).open('rb') as f:
  if hashlib.file_digest(f,'sha256').hexdigest()!=digest: raise ValueError(name)
dest=tempfile.mkdtemp(dir='/workspace',prefix='restore-')
print(dest)
for base in sorted({n.split('.part-')[0] for n in parts}):
 with tempfile.TemporaryFile(dir='/workspace') as archive:
  for name in sorted(n for n in parts if n.startswith(base+'.part-')):
   with (root/name).open('rb') as f:
    import shutil
    shutil.copyfileobj(f,archive)
  archive.seek(0)
  with tarfile.open(fileobj=archive,mode='r:gz') as tar:
   tar.extractall(dest,filter='data')
