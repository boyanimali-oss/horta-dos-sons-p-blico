// Salvamento automático. No site usa o localStorage do navegador. No link do Claude, se o
// localStorage não funcionar, usa o banco do artifact numa pasta particular da pessoa
// (data/users/<id>/save), que só ela lê.
const ESPERA_MS = 10000;

function tentarLocal(chave) {
  try {
    const t = '__teste_salvar';
    localStorage.setItem(t, '1'); localStorage.removeItem(t);
    return {
      tipo: 'local',
      async ler() { const s = localStorage.getItem(chave); return s ? JSON.parse(s) : null; },
      async gravar(obj) { localStorage.setItem(chave, JSON.stringify(obj)); },
      async apagar() { localStorage.removeItem(chave); },
    };
  } catch { return null; }
}

const comPrazo = p => Promise.race([p, new Promise((_, n) => setTimeout(() => n(new Error('prazo')), ESPERA_MS))]);

async function tentarBanco() {
  if (!window.claude?.use) return null;
  try {
    const [db, user] = await comPrazo(Promise.all([window.claude.use('db'), window.claude.use('user')]));
    if (!db || !user) return null;
    const id = await comPrazo(user.id());
    if (!id) return null;
    const doc = db.doc('data/users/' + id + '/save');
    return {
      tipo: 'banco',
      async ler() { const s = await comPrazo(doc.get()); return s.exists ? JSON.parse(s.data().json) : null; },
      async gravar(obj) { await doc.set({ json: JSON.stringify(obj) }); },
      async apagar() { await doc.delete(); },
    };
  } catch { return null; }
}

// Devolve { tipo, ler, gravar, apagar } ou um armazém só na memória (o jogo funciona, mas não guarda).
export async function abrirArmazem(chave) {
  const a = tentarLocal(chave) || await tentarBanco();
  if (!a) {
    let mem = null;
    return { tipo: 'nenhum', async ler() { return mem; }, async gravar(o) { mem = o; }, async apagar() { mem = null; } };
  }
  // grava só quando mudou, uma gravação por vez
  let ultimo = null, gravando = false, pendente = null;
  async function gravar(obj) {
    const s = JSON.stringify(obj);
    if (s === ultimo) return;
    if (gravando) { pendente = obj; return; }
    gravando = true;
    try { await a.gravar(obj); ultimo = s; } catch { /* tenta de novo no próximo ciclo */ }
    gravando = false;
    if (pendente) { const p = pendente; pendente = null; gravar(p); }
  }
  return {
    tipo: a.tipo,
    async ler() { try { const o = await a.ler(); if (o) ultimo = JSON.stringify(o); return o; } catch { return null; } },
    gravar,
    async apagar() { ultimo = null; pendente = null; try { await a.apagar(); } catch { /* nada salvo */ } },
  };
}
