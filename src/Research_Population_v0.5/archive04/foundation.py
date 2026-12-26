"""Sentetik öğrenci modeli 0.2. Tek beceri, aynı güçlükte sorular, beklenen değer güncellemesi.
Yalnızca NumPy gerektirir. Deney sonuçları ve koşul etiketleri bu modüle girmez.
"""
from dataclasses import dataclass
import numpy as np

@dataclass(frozen=True)
class Settings:
    fatigue: float = .05     # Bir sorudan sonraki oransal dikkat kaybı
    motivation: float = .03  # Başarı beklentisine doğru güncelleme katsayısı
    gain: float = 2.0        # Yeniden hatırlama sonrası ek kalıcılık katsayısı
    focus_days: float = .25  # Dikkat açığının yarıya inme süresi
    drive_days: float = 2.   # Motivasyon farkının yarıya inme süresi
    decay: bool = True
    def __post_init__(self):
        if not (0 <= self.fatigue <= 1 and 0 <= self.motivation <= 1
                and 0 <= self.gain <= 100 and 0 < self.focus_days <= 1e5
                and 0 < self.drive_days <= 1e5):
            raise ValueError("Geçersiz dinamik parametre.")

@dataclass(frozen=True)
class Profiles:
    k: np.ndarray   # K, ilk öğretimin hemen ardından doğru yanıt olasılığı
    rate: np.ndarray    # Öğrenme yatkınlığı
    h: np.ndarray   # Başlangıç yarı ömrü, gün
    a: np.ndarray   # Dikkat kapasitesi
    m: np.ndarray   # Başlangıç motivasyonu
    def __post_init__(self):
        arrays = (self.k, self.rate, self.a, self.m, self.h)
        if self.k.ndim != 1 or not self.k.size or any(
                v.shape != self.k.shape or not np.isfinite(v).all() for v in arrays):
            raise ValueError("Profiller eş boyutlu ve sonlu vektörler olmalı.")
        if np.any(self.h <= 0) or any(np.any((v<0)|(v>1)) for v in arrays[:-1]):
            raise ValueError("H pozitif, diğer başlangıç değerleri [0,1] aralığında olmalı.")

def draw(n=10000, seed=20261226, median=14.0, sigma=.55):
    """Bağımsız örnekleme bir başlangıç varsayımıdır."""
    if n < 1 or seed < 0 or median <= 0 or sigma < 0:
        raise ValueError("Geçersiz örnekleme ayarı.")
    r = np.random.default_rng(seed)
    return Profiles(r.beta(2,6,n), r.beta(3,9,n), median*np.exp(sigma*r.normal(size=n)),
                    r.beta(8,2,n), r.beta(7,3,n))

def schedule(days, counts):
    """İlk çalışma günü serbesttir. Aynı gündeki parçalar arasında dinlenme yoktur."""
    if not len(days) or len(days) != len(counts):
        raise ValueError("Gün ve soru listeleri boş olmamalı ve aynı uzunlukta olmalı.")
    d = np.asarray(days, dtype=float)
    q = np.asarray(counts, dtype=float)
    if (d.ndim != 1 or q.ndim != 1 or not np.isfinite(d).all()
            or not np.isfinite(q).all() or np.any(np.diff(d)<0)
            or np.any(q<1) or np.any(q!=np.floor(q)) or q.sum()>10000):
        raise ValueError("Günler sıralı, soru sayıları pozitif tam sayı olmalı.")
    return np.repeat(d, q.astype(int))

MASS = schedule([0],[12])
SPACED = schedule([-14,-7,0],[4,4,4])

@dataclass(frozen=True)
class State:
    k: np.ndarray
    h: np.ndarray
    a: np.ndarray
    m: np.ndarray
    config: Settings = Settings()

    def test(self, delay=28., cfg=None):
        """Test geri bildirim sağlamaz. Farklı gecikmeler birbirinden bağımsız senaryolardır."""
        if not np.isfinite(delay) or delay < 0:
            raise ValueError("Test gecikmesi negatif olamaz.")
        if cfg is None:
            cfg = self.config
        return self.k * np.exp2(-delay/self.h) if cfg.decay else self.k.copy()

def run(z, times, cfg=Settings(), trace=None):
    """Her soruda geri bildirim var. Başlangıç aynı, yalnızca zaman farkları kullanılır."""
    times = np.asarray(times, dtype=float)
    if (times.ndim!=1 or not times.size or not np.isfinite(times).all()
            or np.any(np.diff(times)<0)):
        raise ValueError("En az bir sıralı çalışma zamanı gerekli.")
    k, h, a, m = (v.copy() for v in (z.k,z.h,z.a,z.m))
    last = times[0]
    for j,day in enumerate(times,1):
        gap = day-last
        # Ara boyunca unutma ve başlangıç eğilimlerine dönüş
        prior = k*np.exp2(-gap/h) if cfg.decay else k
        a = z.a + (a-z.a)*np.exp2(-gap/cfg.focus_days)
        m = z.m + (m-z.m)*np.exp2(-gap/cfg.drive_days)
        learning = z.rate*a*m
        # Soru + çözümü inceleme. Her iki takvimde aynı bağıntı kullanılır.
        lost = k-prior
        k = prior + learning*(1-prior)
        h = h*(1 + 4*cfg.gain*learning*prior*lost)
        a = a*(1-cfg.fatigue)
        m = (1-cfg.motivation)*m + cfg.motivation*prior
        if trace is not None:
            trace.append([j,day,prior.mean(),learning.mean(),k.mean(),h.mean(),
                          a.mean(),m.mean()])
        last = day
    return State(k,h,a,m,cfg)

def test_histogram(p):
    """Dört koşullu bağımsız sorunun karışım dağılımı, skor sırası 0..4."""
    p = np.asarray(p,dtype=float)
    if p.ndim!=1 or p.size==0 or not np.all((p>=0)&(p<=1)):
        raise ValueError("Geçerli bir olasılık vektörü gerekli.")
    return np.array([c*np.mean(p**j*(1-p)**(4-j))
                     for j,c in enumerate((1,4,6,4,1))])

def calibrate(unit, target, cfg=Settings(), delay=28.):
    """Tek bir sayı ayarlanır. Girdi profilinin H ölçeği 1 gün olmalı.
    Toplu koşul 12 soruda ara içermediğinden H tüm alıştırma boyunca sabittir.
    """
    state = run(unit,MASS,cfg)
    if not cfg.decay or not np.isfinite(delay) or delay<=0:
        raise ValueError("Kalibrasyon için unutma ve pozitif test gecikmesi gerekir.")
    def f(value):
        return np.mean(state.k*np.exp2(-delay/(value*state.h)))
    lo, hi = 1e-4, 1e5
    if not f(lo) < target < f(hi):
        raise ValueError("Toplu koşul hedefi, izin verilen ölçeklerde erişilebilir değil.")
    for _ in range(65):
        mid = (lo+hi)/2
        if f(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2
