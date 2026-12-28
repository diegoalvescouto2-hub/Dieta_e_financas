# Gera dieta/ e financas/ a partir do index.html. Rode "python3 gerar.py" depois de editar o index.html.
import json, os
base = open('index.html', encoding='utf-8').read()
APPS = {'dieta': ('Dieta', '#173F45', ['hoje','comida','semana','mais']),
        'financas': ('Finanças', '#6b3f1a', ['dinheiro','mais'])}

def troca(s, a, b):
    assert a in s, 'trecho não encontrado: ' + a
    return s.replace(a, b)

for pasta, (nome, cor, abas) in APPS.items():
    s = base
    for a in ['src="config.js"', 'src="pendencias.js"']:
        s = troca(s, a, a.replace('src="', 'src="../'))
    s = troca(s, 'xl.src="xlsx.js"', 'xl.src="../xlsx.js"')
    s = s.replace('href="icon-192.png"', 'href="../icon-192.png"').replace('icon:"icon-192.png"', 'icon:"../icon-192.png"')
    s = troca(s, "register('sw.js')", "register('../sw.js')")
    s = troca(s, 'document.title="Cotidiano"', 'document.title=%s' % json.dumps(nome, ensure_ascii=False))
    s = troca(s, '<title>Cotidiano</title>', '<title>%s</title>' % nome) if '<title>Cotidiano</title>' in s else s
    s = troca(s, '"painel-aba"', '"painel-aba-%s"' % pasta)
    # botão de início volta para a tela principal
    s = troca(s, "onclick=()=>abre(true);", "onclick=()=>location.href='../';")
    s = troca(s, "if(!location.hash)abre(true)", "")
    # só as abas deste app
    s = troca(s, 'TABS.map(', 'TABS.filter(t=>MEUS.includes(t[0])).map(')
    desvio = 'if(e=="dinheiro"){location.href="../financas/#dinheiro";return}' if pasta == 'dieta' else ''
    s = troca(s, 'function vai(e,a){', 'function vai(e,a){if(PLAN[e]&&!MEUS.includes(e)){%s}MEUS.includes(e)||(e=MEUS[0]),' % desvio)
    s = troca(s, 'const TABS=[', 'const MEUS=%s;const TABS=[' % json.dumps(abas))
    if pasta == 'dieta':  # tira o resumo de dinheiro da aba Semana
        s = troca(s, '</body></html>', "<script>new MutationObserver(()=>{for(const h of document.querySelectorAll('#m h2'))if(h.textContent=='Dinheiro da semana')h.closest('section').hidden=true}).observe(document.getElementById('m'),{childList:true,subtree:true})</script></body></html>")
    os.makedirs(pasta, exist_ok=True)
    open(pasta + '/index.html', 'w', encoding='utf-8').write(s)
    icones = [{'src': '../icon-%d.png' % n, 'sizes': '%dx%d' % (n, n), 'type': 'image/png', 'purpose': 'any maskable'} for n in (192, 512)]
    json.dump({'id': './', 'name': nome, 'short_name': nome, 'start_url': './', 'scope': './', 'display': 'standalone',
               'background_color': cor, 'theme_color': cor, 'lang': 'pt-BR', 'icons': icones},
              open(pasta + '/manifest.json', 'w', encoding='utf-8'), ensure_ascii=False)
