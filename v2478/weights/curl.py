"""curlの公開した不具合を、付いているCWEで粗く分ける。python3 -I curl.py vuln.json （https://curl.se/docs/vuln.json 、2026-12-24取得）"""
import collections, hashlib, json, sys
G = {'範囲外の読み書き': (119, 120, 121, 122, 124, 125, 126, 127, 131, 170, 193, 787, 788, 805), '解放後の使用・二重解放・誤った解放': (415, 416, 590, 761, 763, 825),
     '漏れ・資源、未初期化、整数、NULL': (400, 401, 770, 771, 772, 775, 456, 457, 824, 908, 909, 190, 191, 194, 195, 197, 680, 681, 476)}
raw = open(sys.argv[1], 'rb').read(); a, h = collections.Counter(), collections.Counter()
for x in json.loads(raw):
    s = x['database_specific']; i = int(s['CWE']['id'][4:]); g = next((k for k, v in G.items() if i in v), '残り'); a[g] += 1; h[g] += s['severity'] in ('High', 'Critical')
print('sha256', hashlib.sha256(raw).hexdigest()); [print(k, a[k], h[k], sep='\t') for k in (*G, '残り')]; print('計', sum(a.values()), sum(h.values()), sep='\t')
