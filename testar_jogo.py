#!/usr/bin/env python3
"""Prova do Jogo de Carnaval RPG: roda a lógica real do docs/index.html no Node.

Uso: python3 testar_jogo.py
"""
import pathlib
import re
import subprocess
import sys
import tempfile

html = (pathlib.Path(__file__).parent / "docs" / "index.html").read_text(encoding="utf-8")
script = re.search(r"<script>(.*)</script>", html, re.S).group(1)

stub = r"""
const _els = {};
function _el(id) {
  if (!_els[id]) _els[id] = { id, value: '', textContent: '', innerHTML: '',
    getContext: () => ({ clearRect(){}, fillText(){}, set fillStyle(v){}, set font(v){}, set textAlign(v){} }) };
  return _els[id];
}
global.document = { getElementById: _el };
const _store = {};
global.localStorage = {
  getItem: k => (k in _store ? _store[k] : null),
  setItem: (k, v) => { _store[k] = String(v); },
};
_el('estado').value = 'Rio de Janeiro';
_el('tipo').value = 'escola';
"""

checks = r"""
let _ok = 0, _total = 0;
function check(nome, cond) {
  _total++;
  if (cond) { _ok++; console.log('✅ ' + nome); }
  else { console.log('❌ ' + nome); }
}
Math.random = () => 0.5;  // sorte fixa: retorno = público x 1,15

check('27 estados do Brasil', ESTADOS.length === 27);
check('caixa inicial R$ 200.000', caixa === 200000 && ano === 1);

montar();  // escola no Rio: -50.000
check('montar escola no Rio debita R$ 50.000', caixa === 150000 && atracoes.length === 1);
_el('estado').value = 'São Paulo'; _el('tipo').value = 'bloco';
montar();  // bloco em SP: -10.000
check('montar bloco em SP debita R$ 10.000', caixa === 140000 && atracoes.length === 2);

superDesfile();  // sem temporada rodada, não pode premiar
check('Super Desfile antes da temporada é bloqueado', titulos === 0 && caixa === 140000);

temporada();  // 103.500 + 28.750 = 132.250 de ingressos, +30 XP
check('temporada paga ingressos e dá 30 XP', caixa === 272250 && ano === 2 && xp === 30);

treinar();  // -5.000, +1 habilidade, +20 XP
check('treino na quadra sobe habilidade e XP',
  caixa === 267250 && hab.bateria + hab.fantasia + hab.harmonia === 4 && xp === 50);

votar(2); votar(2); votar(0);
check('escolha do samba na quadra conta votos', votos[2] === 2 && _el('sambaMsg').textContent.includes('Rei da Avenida'));

superDesfile();  // prêmio 100.000, +100 XP, título
check('Super Desfile no Rio premia e dá título + 100 XP',
  caixa === 367250 && titulos === 1 && xp === 150 && nivel() === 2);
check('campeã vira Campeã do Brasil, presidente vira Rei com cadeira na Liga',
  _el('msg').innerHTML.includes('Campeã do Brasil') &&
  _el('msg').innerHTML.includes('Rei do Carnaval') &&
  _el('msg').innerHTML.includes('cadeira cativa na Liga') &&
  _el('msg').innerHTML.includes('escolher quando desfilar'));

superDesfile();  // repetir na mesma temporada não pode farmar prêmio/XP
check('Super Desfile repetido na mesma temporada é bloqueado',
  caixa === 367250 && titulos === 1 && xp === 150);

escolherDia('sábado');
check('campeã escolhe o dia do próximo desfile', _el('msg').innerHTML.includes('sábado'));

novo();
check('novo jogo zera caixa, XP, títulos, habilidades e votos',
  caixa === 200000 && ano === 1 && atracoes.length === 0 && xp === 0 &&
  titulos === 0 && hab.bateria + hab.fantasia + hab.harmonia === 3 &&
  votos.every(v => v === 0));

console.log(`\n${_ok}/${_total} provas aprovadas`);
process.exit(_ok === _total ? 0 : 1);
"""

with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(stub + script + checks)
    path = f.name

result = subprocess.run(["node", path], text=True, capture_output=True)
print(result.stdout, end="")
if result.stderr:
    print(result.stderr, file=sys.stderr)
sys.exit(result.returncode)
