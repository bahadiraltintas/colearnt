"""Python 3 ile paket denetimi. --tam seçeneği NumPy ile matematik uyumunu da denetler."""
import sys,subprocess,json,tempfile
from pathlib import Path
from population import ROOT,sha
def check(full):
    hashes=json.loads((ROOT/'package_manifest.json').read_text(encoding='utf-8'))
    for k,v in hashes.items():
        if sha(ROOT/k)!=v:raise RuntimeError('Dosya sürümü farklı. '+k)
    print(len(hashes),'dosya özeti doğrulandı.',flush=True)
    subprocess.run([sys.executable,'-B','-m','unittest','discover','-v'],cwd=ROOT,check=True)
    if full:
        import numpy as np
        import generate,compatibility04
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'data'
            generate.produce(out)
            for k in (ROOT/'data').rglob('*'):
                if k.is_file() and sha(out/k.relative_to(ROOT/'data'))!=sha(k):
                    raise RuntimeError('Üretim farklı. Sürümü kontrol edin. '+str(k))
        q=compatibility04.rebuild()
        target=json.loads((ROOT/'archive04'/'target.json').read_text())
        np.testing.assert_allclose(q,target,rtol=0,atol=5.1e-12)
        print('Nüfus, v0.4 matematik katmanı ve önceki 10.000 kişi yeniden üretildi. 25 hücre uyuştu.')
if __name__=='__main__':check('--tam' in sys.argv)
