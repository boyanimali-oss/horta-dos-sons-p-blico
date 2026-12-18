// Relógio da fazenda (TimeManager): anda de 10 em 10 minutos, dias de 28 em 28 por estação, 4 estações.
// Regras em dados/fazendinha.json -> tempo. A virada do dia é feita pela simulação (dormir), não aqui.
export function criarTempo(cfg, eventos, salvo = null) {
  const s = {
    ano: 1, estacao: 0, dia: 1,
    hora: cfg.hora_inicio, minuto: 0, acumulado: 0,
    ...(salvo || {}),
  };

  function passo() {
    s.minuto += cfg.minutos_por_passo;
    while (s.minuto >= 60) { s.minuto -= 60; s.hora++; }
    eventos.emitir('horaMudou', { hora: s.hora, minuto: s.minuto });
    // passou do limite (02:00 = 26h): o dia acaba sozinho
    if (s.hora * 60 + s.minuto >= cfg.hora_limite * 60) eventos.emitir('fimDoDia', { desmaiou: true });
  }

  return {
    // dt em segundos de jogo real; quem chama decide quando o relógio está parado
    atualizar(dt) {
      s.acumulado += dt;
      while (s.acumulado >= cfg.segundos_por_passo) {
        s.acumulado -= cfg.segundos_por_passo;
        passo();
      }
    },
    // próximo dia às 06:00; troca a estação depois do dia 28 e o ano depois da 4ª estação
    proximoDia() {
      s.dia++;
      if (s.dia > cfg.dias_por_estacao) {
        s.dia = 1;
        s.estacao++;
        if (s.estacao >= cfg.estacoes.length) { s.estacao = 0; s.ano++; }
      }
      s.hora = cfg.hora_inicio; s.minuto = 0; s.acumulado = 0;
    },
    get ano() { return s.ano; },
    get dia() { return s.dia; },
    get hora() { return s.hora; },
    get minuto() { return s.minuto; },
    get estacao() { return cfg.estacoes[s.estacao]; },
    // 0 de manhã cedo .. 1 no limite da noite
    get fracaoDoDia() {
      return ((s.hora - cfg.hora_inicio) * 60 + s.minuto) / ((cfg.hora_limite - cfg.hora_inicio) * 60);
    },
    serializar() { return { ...s }; },
  };
}
