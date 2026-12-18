// Microfone: ouve a criança e diz se a palavra saiu certa.
// 1) No site com o modelo (phon.js + model/): IA de fonemas no navegador, compara com os erros típicos do som.
// 2) No Claude (capacidade "dictation"): texto reconhecido comparado com a palavra inteira.
// 3) Sem nenhum dos dois: null (o terapeuta aprova com a tecla 1).
import { estaFalando } from './voz.js';
let ditado = null, escuta = null; // escuta = quem está ouvindo agora { final, estado }
(async () => {
  try {
    if (!window.claude?.use) return;
    const d = await window.claude.use('dictation');
    if (!d) return;
    d.onFinal(h => escuta?.final(h));
    d.onState(h => escuta?.estado(h));
    ditado = d;
  } catch (e) { ditado = null; }
})();

const ia = () => !!(window.HORTA_EXT && window.HORTA_EXT.available());
export function modo() { return ia() ? 'ia' : ditado ? 'ditado' : null; }
// a IA pode começar a ouvir sozinha; o ditado precisa de um toque/tecla da pessoa
export function automatico() { return modo() === 'ia'; }

const normalizar = t => String(t || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z\s]/g, ' ');

function confere(texto, palavra) {
  const ditas = normalizar(texto).split(/\s+/).filter(Boolean), alvo = normalizar(palavra).trim();
  if (!ditas.length) return { ok: false, vazio: true };
  const ok = ditas.some(w => w === alvo || w === alvo + 's' || w === alvo + 'es' || w === alvo + 'zinho' || w === alvo + 'zinha')
    || ditas.join('') === alvo.replace(/\s/g, '');
  return { ok, vazio: false, ouvido: texto.trim() };
}

// IMPORTANTE: no modo ditado, chame ouvir() direto do evento de tecla/clique (o navegador exige).
export function ouvir(palavra, { pid, rigor, aoEstado } = {}) {
  if (ia()) {
    return window.HORTA_EXT.listen({ w: palavra }, { pid, rigor, onState: s => aoEstado?.(s) })
      .then(r => ({ ok: !!r.ok, vazio: !!r.empty, dica: r.feedback || '' }));
  }
  if (!ditado) return Promise.resolve(null);
  let texto = '', fim, parar;
  const p = new Promise(r => (fim = r));
  const encerrar = () => { clearTimeout(parar); try { ditado.stop().catch(() => {}); } catch (e) {} };
  const minha = {
    final({ text }) { texto += ' ' + text; clearTimeout(parar); parar = setTimeout(encerrar, 600); },
    estado({ state }) {
      if (state === 'listening') aoEstado?.('listening');
      else if (state === 'idle') { if (escuta === minha) escuta = null; clearTimeout(parar); fim(confere(texto, palavra)); }
    },
  };
  escuta = minha;
  ditado.start().catch(err => { if (escuta === minha) escuta = null; fim({ ok: false, erro: String(err?.reason || err?.code || err) }); });
  parar = setTimeout(encerrar, 6000);
  return p;
}

// carrega o modelo da IA se o site tiver os arquivos (no Claude eles não existem e nada acontece)
export async function prepararIA(cfgIA, aoProgresso) {
  if (window.claude?.use) return false; // dentro do Claude: o modelo não está lá, usa o ditado
  try {
    const r = await fetch(cfgIA.ipa, { method: 'HEAD' });
    if (!r.ok) return false;
  } catch (e) { return false; }
  window.HORTA_MODEL = { model: cfgIA.modelo, vocab: cfgIA.vocab, ipa: cfgIA.ipa, ort: cfgIA.ort, size: cfgIA.tamanho };
  await new Promise((ok, erro) => {
    const s = document.createElement('script');
    s.src = cfgIA.script; s.onload = ok; s.onerror = erro;
    document.head.appendChild(s);
  });
  window.HORTA_EXT.onStatus(st => aoProgresso?.(st));
  window.HORTA_EXT.preload();
  return true;
}

// Conversa com os NPCs: ouve qualquer frase (só no modo ditado; a IA de fonemas não transcreve frases).
// Ignora o que chega enquanto a voz do jogo está falando (senão o microfone escuta o próprio NPC).
// IMPORTANTE: chame direto do evento de tecla/clique. Devolve { texto: Promise<string|null>, parar() }.
export const podeConversar = () => !ia() && !!ditado;
export function escutarLivre({ aoEstado, silencio_ms = 900, max_ms = 20000 } = {}) {
  if (!podeConversar()) return null;
  let texto = '', fim, parar, prazo, acabou = false;
  const p = new Promise(r => (fim = r));
  const encerrar = () => { clearTimeout(parar); clearTimeout(prazo); try { ditado.stop().catch(() => {}); } catch (e) {} };
  const terminar = () => { if (acabou) return; acabou = true; if (escuta === minha) escuta = null; encerrar(); aoEstado?.('idle'); fim(texto.trim() || null); };
  const minha = {
    final({ text }) {
      if (estaFalando()) return; // é a voz do NPC (ou a gravação)
      texto += ' ' + text; clearTimeout(parar); parar = setTimeout(encerrar, silencio_ms);
    },
    estado({ state }) {
      if (state === 'listening') aoEstado?.('listening');
      else if (state === 'idle') terminar();
    },
  };
  escuta = minha;
  ditado.start().catch(() => terminar());
  prazo = setTimeout(encerrar, max_ms);
  return { texto: p, parar: terminar };
}
