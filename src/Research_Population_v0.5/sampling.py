"""Sabit bir öğrenci topluluğundan tekrarlanabilir örneklem ve grup ataması.

Bu modül öğrenci üretmez, ölçüm yapmaz ve girdiye yazmaz. Örnek kullanım

    ilk = plan(rows, seed=120, unit='class_id', n_units=12)
    kullanilan = [x['student_id'] for x in ilk]
    ikinci = plan(rows, seed=121, unit='class_id', exclude=kullanilan)

İkinci çalışmada önceki sınıflar dışarıda kalır. Bir öğretmenin tüm sınıflarını
birlikte tutmak için her iki çalışmada da teacher_id birimini kullanın.
"""
from collections import defaultdict
from collections.abc import Mapping
from hashlib import sha256
import json


def _label(value, field):
    if (not isinstance(value, str) or not value.strip() or value != value.strip()
            or not value.isprintable()):
        raise ValueError(f"{field} boş olmayan ve kenarlarında boşluk bulunmayan metin olmalı.")
    return value


def _rank(seed, stage, key):
    # Alanları ayırmak için sabit bir JSON gösterimi kullanılır.
    data = json.dumps([seed, stage, key], ensure_ascii=True, separators=(',', ':'))
    return sha256(data.encode('ascii')).digest(), key


def _quotas(groups, count, total, seed):
    """En büyük kalan yöntemiyle tam sayı örneklem büyüklükleri."""
    quotas, remainder = {}, {}
    for band, ids in groups.items():
        quotas[band], remainder[band] = divmod(count * len(ids), total)
    order = sorted(groups, key=lambda b: (-remainder[b], _rank(seed, 'quota', b)))
    for band in order[:count - sum(quotas.values())]:
        quotas[band] += 1
    return quotas


def plan(rows, *, seed, unit='student_id', n_units=None, arms=('A', 'B'),
         stratify=None, exclude=()):
    """Öğrenci koduna göre sıralı student_id, unit_id ve arm kayıtları döndürür.

    rows, araştırmaya uygun öğrencilerin kayıtlarıdır. Her öğrenci kodu bir kez
    bulunmalı. Kodlar ve grup etiketleri metindir, seed negatif olmayan tamsayıdır.
    unit öğrenci, sınıf veya öğretmen olabilir (student_id, class_id, teacher_id).
    Kümeli çalışmalarda tam sınıflar veya tam öğretmen grupları verin. Fonksiyon
    yalnızca kendisine verilen kayıtları görebilir.

    exclude, rows içindeki önceki öğrenci kodlarını alır. Bir öğrenci dışlanınca
    aynı birimin tüm üyeleri elenir. n_units dışlamadan sonra seçilecek birim
    sayısıdır. None, uygun birimlerin tamamını seçer. Her birim tek kola girer.
    Kollar arasında birim sayısı farkı en çok birdir. Kümeler farklı boydaysa
    öğrenci sayıları daha fazla farklılaşabilir.

    stratify='band' yalnız öğrenci düzeyinde kullanılabilir. Uygun dilimlerin
    paylarına göre en büyük kalan yöntemi ile örnek alınır. Her dilimde ve
    toplamda kol büyüklükleri en fazla bir öğrenci farklılaşır. Çok küçük
    dilimler örnekte veya bazı kollarda yer almayabilir.

    Sıralamalar ayrı aşama etiketleri ve tohumla yapılır. Satır sırası ve küresel
    rastgele sayı üreticisi etkisizdir. Atama sonuçlarını izlemek için çalışma
    tanımını, population sürümünü ve dönen kayıtları birlikte saklayın.
    """
    if type(seed) is not int or seed < 0:
        raise ValueError("seed negatif olmayan tamsayı olmalı.")
    if unit not in ('student_id', 'class_id', 'teacher_id'):
        raise ValueError("Birim student_id, class_id veya teacher_id olmalı.")
    if stratify is not None and (stratify != 'band' or unit != 'student_id'):
        raise ValueError("Dilimleme sadece öğrenci düzeyinde band ile yapılabilir.")
    if not isinstance(arms, (tuple, list)) or not arms:
        raise ValueError("En az bir kolu sıralı liste veya demet olarak verin.")
    labels = tuple(_label(a, 'arm') for a in arms)
    if len(set(labels)) != len(labels):
        raise ValueError("Kol adları benzersiz olmalı.")
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError("Boş olmayan öğrenci listesi veya demeti gerekli.")

    students, members, bands = {}, defaultdict(list), {}
    for row in rows:
        if not isinstance(row, Mapping):
            raise ValueError("Her kayıt alan adlarını değerlerle eşlemeli.")
        student = _label(row.get('student_id'), 'student_id')
        if student in students:
            raise ValueError(f"Yinelenen öğrenci kodu {student}")
        key = _label(row.get(unit), unit)
        students[student] = key
        members[key].append(student)
        bands[key] = _label(row.get('band'), 'band') if stratify else ''

    if isinstance(exclude, (str, bytes, Mapping)) or not hasattr(exclude, '__iter__'):
        raise ValueError("exclude öğrenci kodlarından oluşan bir koleksiyon olmalı.")
    blocked = set()
    for student in exclude:
        student = _label(student, 'exclude')
        if student not in students:
            raise ValueError(f"Dışlanan öğrenci girdide yok {student}")
        blocked.add(students[student])
    total = len(members) - len(blocked)
    count = total if n_units is None else n_units
    if type(count) is not int or count < len(labels) or count > total:
        raise ValueError("Her kola en az bir uygun birim atanabilmeli ve örneklem evreni aşmamalı.")

    groups = defaultdict(list)
    for key in members:
        if key not in blocked:
            groups[bands[key]].append(key)
    quotas = _quotas(groups, count, total, seed)
    arm_order = sorted(labels, key=lambda x: _rank(seed, 'arm', x))
    output = []
    cursor = 0
    for band in sorted(groups, key=lambda b: _rank(seed, 'band', b)):
        ranked = sorted(groups[band], key=lambda k: _rank(seed, 'sample', k))
        selected = sorted(ranked[:quotas[band]], key=lambda k: _rank(seed, 'assign', k))
        # Aynı döngü kaldığı yerden sürer. Her kesitte ve toplamda fark en çok bir.
        for key in selected:
            label = arm_order[cursor % len(arm_order)]
            cursor += 1
            for student in members[key]:
                output.append({'student_id': student, 'unit_id': key, 'arm': label})
    return sorted(output, key=lambda r: r['student_id'])
