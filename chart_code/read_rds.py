"""Minimal reader for R .rds files (XDR serialization, v2/v3) holding a data.frame
of numeric, integer, logical, character and factor columns. Returns a pandas DataFrame."""
import gzip, struct, sys
import numpy as np, pandas as pd

NA_INT = -2147483648

class R:
    def __init__(self, b):
        self.b, self.p, self.refs = b, 0, []
    def i(self):
        v = struct.unpack('>i', self.b[self.p:self.p+4])[0]; self.p += 4; return v
    def raw(self, n):
        v = self.b[self.p:self.p+n]; self.p += n; return v
    def length(self):
        n = self.i()
        if n == -1:
            hi, lo = self.i(), self.i(); n = (hi << 32) + lo
        return n
    def item(self):
        f = self.i(); t = f & 0xFF
        has_attr, has_tag = bool(f & (1 << 9)), bool(f & (1 << 10))
        if t in (254, 253, 242, 241, 251, 247, 252): return None
        if t == 255:  # REFSXP
            idx = f >> 8
            if idx == 0: idx = self.i()
            return self.refs[idx - 1]
        if t == 1:  # SYMSXP
            s = self.item(); self.refs.append(('sym', s)); return ('sym', s)
        if t in (2, 6, 17, 3, 5):  # pairlist-like
            attr = self.item() if has_attr else None
            tag = self.item() if has_tag else None
            car = self.item(); cdr = self.item()
            out = [(tag[1] if tag else None, car)]
            if isinstance(cdr, PL): out += cdr.items
            return PL(out)
        if t == 9:  # CHARSXP
            n = self.i()
            return None if n == -1 else self.raw(n).decode('utf-8', 'replace')
        if t in (10, 13):
            n = self.length(); v = np.frombuffer(self.raw(4*n), '>i4').astype(np.int64)
            return self._attrs(Vec(v, 'int' if t == 13 else 'lgl'), has_attr)
        if t == 14:
            n = self.length(); v = np.frombuffer(self.raw(8*n), '>f8').astype(float)
            return self._attrs(Vec(v, 'real'), has_attr)
        if t == 16:
            n = self.length(); v = [self.item() for _ in range(n)]
            return self._attrs(Vec(v, 'str'), has_attr)
        if t in (19, 20):
            n = self.length(); v = [self.item() for _ in range(n)]
            return self._attrs(Vec(v, 'list'), has_attr)
        if t == 238:  # ALTREP
            info = self.item(); state = self.item(); attr = self.item()
            cls = info.items[0][1][1] if isinstance(info, PL) else None
            if cls == 'compact_intseq':
                n, start, step = state.v[:3]
                v = Vec(np.arange(int(start), int(start) + int(n) * int(step), int(step)), 'int')
            elif cls == 'compact_realseq':
                n, start, step = state.v[:3]
                v = Vec(start + step * np.arange(int(n)), 'real')
            elif isinstance(state, PL):
                v = state.items[0][1]
            elif isinstance(state, Vec) and state.kind == 'list':
                v = state.v[0]
            else:
                v = state
            if isinstance(attr, PL): v.attr = dict(attr.items)
            return v
        raise ValueError(f'unsupported SEXP type {t} at {self.p}')
    def _attrs(self, v, has):
        if has:
            a = self.item(); v.attr = dict(a.items) if isinstance(a, PL) else {}
        return v

class PL:
    def __init__(self, items): self.items = items
class Vec:
    def __init__(self, v, kind): self.v, self.kind, self.attr = v, kind, {}

def col(v):
    if v.kind in ('int', 'lgl'):
        a = v.v.astype(float); a[v.v == NA_INT] = np.nan
        lev = v.attr.get('levels')
        if lev is not None:
            labels = np.array(lev.v, dtype=object)
            return pd.Categorical.from_codes(np.where(np.isnan(a), -1, a - 1).astype(int), labels)
        return a
    if v.kind == 'real': return v.v
    if v.kind == 'str': return np.array(v.v, dtype=object)
    raise ValueError(v.kind)

def read_rds(path):
    b = gzip.open(path).read()
    r = R(b)
    assert r.raw(2) == b'X\n', 'only XDR format supported'
    ver = r.i(); r.i(); r.i()
    if ver == 3: r.raw(r.i())
    obj = r.item()
    names = obj.attr['names'].v
    return pd.DataFrame({n: col(c) for n, c in zip(names, obj.v)})

if __name__ == '__main__':
    d = read_rds(sys.argv[1]); print(d.shape); print(d.head()); print(d.dtypes)
