/* Lo primero que se carga en la demostración, en la página y en la app: hora fija y nada guardado en el navegador. */
(() => {
  /* siempre un miércoles de junio, para que el horario y la luz cuadren se abra cuando se abra */
  const Real = Date;
  let salto = 0;
  window.RELOJ = luz => { const [h, m] = {tarde: [21, 50], noche: [23, 30]}[luz] || [11, 20]; salto = new Real(2026, 5, 17, h, m).getTime() - Real.now(); };
  RELOJ(new URLSearchParams(location.search).get('luz'));
  window.Date = class extends Real {
    constructor(...a){ if (a.length) super(...a); else super(Real.now() + salto); }
    static now(){ return Real.now() + salto; }
    getTimezoneOffset(){ return -120; }  // el sol de España, también para quien lo abra desde otro huso
  };
  /* la memoria dura lo que la página abierta y no se mezcla con otras páginas del mismo dominio */
  const mem = new Map();
  Object.defineProperty(window, 'localStorage', {value: {getItem: k => mem.has(k) ? mem.get(k) : null, setItem: (k, v) => { mem.set(k, String(v)); }, removeItem: k => { mem.delete(k); }}});
  delete Navigator.prototype.serviceWorker;
})();
