"""Ćirilica u latinicu."""
C=dict(zip('абвгдђежзијклљмнњопрстћуфхцчџш',['a','b','v','g','d','đ','e','ž','z','i','j','k','l','lj','m','n','nj','o','p','r','s','t','ć','u','f','h','c','č','dž','š']))
C.update({'ѓ':'đ','ќ':'ć','ѕ':'z'})
def lat(t): return ''.join((C[c.lower()].capitalize() if c.isupper() else C[c]) if c.lower() in C else c for c in t)
