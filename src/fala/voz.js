// Voz do sistema (speechSynthesis) em português do Brasil para as falas dos personagens.
let cfg = { velocidade: 0.95, tom: 1.05, ligada: true };
let voz = null;
const temVoz = 'speechSynthesis' in window;

function escolherVoz() {
  if (!temVoz) return;
  const vs = speechSynthesis.getVoices().filter(v => /^pt(-|_)BR/i.test(v.lang));
  voz = vs.find(v => /google|natural|neural|luciana|francisca|maria/i.test(v.name)) || vs[0] || null;
}
if (temVoz) { escolherVoz(); speechSynthesis.onvoiceschanged = escolherVoz; }

export function configurarVoz(c) { cfg = { ...cfg, ...c }; }
export function vozLigada() { return temVoz && cfg.ligada; }
export function ligarVoz(v) { cfg.ligada = v; if (!v) calar(); }

// texto que vai para a voz: sem barras de fonema, aspas e quebras de linha
const limpar = t => String(t || '').replace(/\/([A-ZÇ]+)\//g, '$1').replace(/["“”]/g, '').replace(/\s*\n\s*/g, '. ');

// ---- gravações do David (dados/gravacoes.json): frase gravada toca no lugar da voz do sistema ----
// Se o texto COMEÇA com uma frase gravada, toca a gravação e a voz do sistema fala só o resto.
let gravacoes = [], nomes = {}, pasta = '', tocando = null;
const palavrasDe = t => String(t || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9\s]/g, ' ').split(/\s+/).filter(Boolean);
export function configurarGravacoes(g) {
  pasta = g.pasta || '';
  gravacoes = (g.frases || []).map(f => ({ palavras: palavrasDe(f.texto), arquivo: f.arquivo })).sort((a, b) => b.palavras.length - a.palavras.length);
  nomes = Object.fromEntries(Object.entries(g.nomes || {}).map(([n, a]) => [palavrasDe(n).join(' '), a]));
}
// gravação do nome da criança (se o David gravou), ou null
export const gravacaoDoNome = nome => nomes[palavrasDe(nome).join(' ')] || null;
function tocarArquivo(arquivo) {
  return new Promise(fim => {
    if (!vozLigada()) return fim();
    const a = new Audio(pasta + arquivo);
    const ok = () => { if (tocando === a) tocando = null; fim(); };
    a.onended = ok; a.onerror = ok;
    tocando = a;
    a.play().catch(ok);
  });
}
// toca gravações em sequência (arquivos de dados/gravacoes.json)
export async function tocar(arquivos) {
  calar();
  for (const a of [].concat(arquivos)) await tocarArquivo(a);
}
function separarGravacao(texto) {
  const orig = limpar(texto).split(/\s+/).filter(Boolean);
  const norm = orig.map(w => palavrasDe(w).join(''));
  for (const g of gravacoes) {
    // casa palavra por palavra, pulando pedaços que eram só pontuação
    let i = 0, k = 0;
    while (k < g.palavras.length && i < norm.length) { if (!norm[i]) { i++; continue; } if (norm[i] !== g.palavras[k]) break; i++; k++; }
    if (k === g.palavras.length) return { arquivo: g.arquivo, resto: orig.slice(i).join(' ') };
  }
  return null;
}
// a voz do jogo está falando? (voz do sistema ou gravação)
export const estaFalando = () => !!tocando || (temVoz && speechSynthesis.speaking);

export function calar() {
  if (tocando) { const a = tocando; tocando = null; a.pause(); a.onended?.(); }
  if (temVoz) speechSynthesis.cancel();
}

// fala o texto; a promessa resolve quando termina (ou logo, se não houver voz)
export function falar(texto) {
  const g = vozLigada() && texto ? separarGravacao(texto) : null;
  if (g) return tocar(g.arquivo).then(() => (/[a-z0-9]/i.test(palavrasDe(g.resto).join('')) ? falarSistema(g.resto) : undefined));
  return falarSistema(texto);
}
function falarSistema(texto) {
  return new Promise(fim => {
    if (!vozLigada() || !texto) return fim();
    try {
      speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(limpar(texto));
      u.lang = 'pt-BR'; if (voz) u.voice = voz;
      u.rate = cfg.velocidade; u.pitch = cfg.tom;
      let feito = false; const ok = () => { if (!feito) { feito = true; fim(); } };
      u.onend = ok; u.onerror = ok;
      // segurança: alguns navegadores não avisam o fim
      setTimeout(ok, 1500 + limpar(texto).length * 90);
      speechSynthesis.speak(u);
    } catch (e) { fim(); }
  });
}
