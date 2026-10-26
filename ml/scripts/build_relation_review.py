"""Build a local, non-authorizing visual review page from existing evidence."""

import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ml/src"))
from audit_b3c_authorization import CANDIDATES, MANIFESTS, _original_labels, _records

from solanumia_ml.splitting import prepare_grouped_records
from solanumia_ml.visual_audit import load_candidates, load_manifest_references

REPORT = ROOT / "reports/decisiones-pendientes-desarrollo.md"
OUTPUT = ROOT / "reports/visor-relaciones-desarrollo.html"
ROOTS = {
    "plantvillage-emmarex-plantdisease": ROOT / "data/raw/plantvillage/PlantVillage",
    "tomato-village-mamta-joshi-gehlot-github": ROOT / "data/raw/tomato_village/Variant-a(Multiclass Classification)",
}


def build():
    section = REPORT.read_text(encoding="utf-8").split("## Relaciones pendientes y hoja de decisión", 1)[1].split("## Decisiones de grupo", 1)[0]
    ids = re.findall(r"^\| `([^`]+ \|\| [^`]+)` \|", section, re.MULTILINE)
    if len(ids) != 18 or len(set(ids)) != 18:
        raise ValueError("Se esperaban exactamente 18 relaciones distintas")
    refs = load_manifest_references(MANIFESTS)
    candidates = {c.candidate_id: c for c in load_candidates(CANDIDATES, refs)}
    records = _records()
    groups = {(r.key.source_id, r.key.image_path): r.group_id for r in prepare_grouped_records(records, _original_labels(records))}
    cards = []
    for index, candidate_id in enumerate(ids, 1):
        candidate = candidates[candidate_id]
        photos = []
        for ref in (candidate.first, candidate.second):
            root = ROOTS[ref.source_id].resolve()
            path = (root / ref.image_path).resolve()
            if not path.is_relative_to(root) or not path.is_file():
                raise ValueError(f"Ruta de fotografía inválida o inexistente: {ref.stable_id}")
            url = quote(path.relative_to(ROOT).as_posix(), safe="/")
            warning = '<p class="warning">Imagen publicada en test/; solo para revisar la relación.</p>' if ref.image_path.startswith("test/") else ""
            esc = html.escape
            photos.append(f'''<figure><img src="../{url}" alt="Fotografía {esc(ref.stable_id, quote=True)}" loading="lazy"><figcaption><p><b>Fuente:</b> {esc(ref.source_id)}</p><p><b>Etiqueta:</b> {esc(ref.original_label)}</p><p><b>ID:</b> <code>{esc(ref.stable_id)}</code></p><p><b>Grupo registrado:</b> <code>{esc(groups[(ref.source_id, ref.image_path)])}</code></p>{warning}</figcaption></figure>''')
        data = html.escape(json.dumps({"candidate_id": candidate_id, "first_id": candidate.first.stable_id, "second_id": candidate.second.stable_id}, ensure_ascii=False), quote=True)
        cards.append(f'''<article class="card" data-identifiers="{data}"><h2>Relación {index:02d} <span> / 18</span></h2><p class="meta">Distancia aHash registrada: {candidate.hamming_distance_ahash_8x8} · {html.escape(candidate.risk)}</p><div class="pair">{''.join(photos)}</div><div class="inputs"><label>Decisión<select class="decision"><option value="pendiente_de_revision">Pendiente de revisión</option><option value="misma_fotografia">Misma fotografía</option><option value="fotografias_diferentes">Fotografías diferentes</option></select></label><label>Fecha de revisión<input class="date" type="date"></label><label class="notes">Observaciones<textarea class="observations" rows="2"></textarea></label></div></article>''')
    page = '''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Revisión de relaciones · SolanumIA</title><style>
:root{color-scheme:light;--ink:#183128;--green:#1f5b43;--paper:#f7f8f2;--mist:#e4ece0;--alert:#a63e2d}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 system-ui,sans-serif}header,main{max-width:1200px;margin:auto;padding:1.5rem}header{border-bottom:2px solid var(--green)}h1,h2{font-family:Georgia,serif;line-height:1.2}h1{font-size:clamp(2rem,5vw,3rem);margin:.3rem 0}h2{margin:0}h2 span,.meta{font: .9rem system-ui;color:#405b4b}.eyebrow{text-transform:uppercase;letter-spacing:.12em;font-size:.75rem;font-weight:700}.notice{max-width:75ch}.toolbar{display:flex;align-items:center;gap:1rem;flex-wrap:wrap}button{background:var(--green);color:white;border:0;border-radius:.5rem;padding:.8rem 1.1rem;font:inherit;font-weight:700;cursor:pointer}button:focus-visible,select:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid #a63e2d;outline-offset:2px}.card{background:white;border:1px solid #c9d9c9;border-radius:1rem;padding:1.25rem;margin:1.5rem 0}.pair{display:grid;grid-template-columns:1fr 1fr;gap:1rem}figure{margin:0;min-width:0;background:var(--mist);border-radius:.5rem;overflow:hidden}img{display:block;width:100%;height:320px;object-fit:contain;background:#e7eae4}figcaption{padding:1rem}figcaption p{margin:.3rem 0}code{overflow-wrap:anywhere;font-size:.8rem}.warning{color:#842a1d;font-weight:700}.inputs{display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin-top:1rem}label{font-weight:700}select,input,textarea{display:block;width:100%;font:inherit;padding:.6rem;border:1px solid #75877b;border-radius:.4rem;background:white;color:var(--ink)}textarea{resize:vertical}.notes{grid-column:1/-1}@media(max-width:700px){.pair,.inputs{grid-template-columns:1fr}.notes{grid-column:auto}img{height:260px}header,main{padding:1rem}}
</style></head><body><header><p class="eyebrow">SolanumIA · Cuaderno de revisión</p><h1>Revisar relaciones</h1><p class="notice">18 pares de fotografías. Las decisiones son propuestas humanas: no cambian grupos, reservas ni autorizaciones. Los cambios solo están en esta página hasta exportar el JSON; exporte antes de cerrar.</p><div class="toolbar"><button id="import" type="button">Importar decisiones JSON</button><input id="file" type="file" accept=".json,application/json" hidden><button id="export" type="button">Exportar decisiones JSON</button><span id="counter" aria-live="polite"></span><span id="status" role="status" aria-live="polite"></span></div></header><main>''' + "\n".join(cards) + '''</main><script>
document.querySelectorAll('img').forEach(img => {img.addEventListener('error', () => {const p = document.createElement('p'); p.className='warning'; p.textContent='No se pudo cargar la fotografía. Compruebe que el visor sigue en reports/ y que el archivo local existe.'; img.replaceWith(p);});});
const cards = [...document.querySelectorAll('.card')];
const status = document.querySelector('#status');
const fileInput = document.querySelector('#file');
const allowed = new Set(['pendiente_de_revision', 'misma_fotografia', 'fotografias_diferentes']);
function currentDecisions() {
  return cards.map(card => ({...JSON.parse(card.dataset.identifiers), decision: card.querySelector('.decision').value, fecha: card.querySelector('.date').value, observaciones: card.querySelector('.observations').value}));
}
function updateCounter() {
  const reviewed = currentDecisions().filter(item => item.decision !== 'pendiente_de_revision').length;
  document.querySelector('#counter').textContent = `Revisadas: ${reviewed} \u00b7 Pendientes: ${cards.length - reviewed}`;
}
function validDate(value) {
  if (value === '') return true;
  if (!/^\\d{4}-\\d{2}-\\d{2}$/.test(value)) return false;
  const [year, month, day] = value.split('-').map(Number);
  if (year < 1 || month < 1 || month > 12 || day < 1) return false;
  const days = [31, (year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0)) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  return day <= days[month - 1];
}
function validatePayload(payload) {
  if (!payload || typeof payload !== 'object' || Array.isArray(payload) || payload.schema_version !== 1 || payload.tipo !== 'propuestas_humanas_no_aplicadas' || !Array.isArray(payload.decisions) || payload.decisions.length !== cards.length) throw new Error('El archivo debe tener la versi\u00f3n 1, el tipo esperado y exactamente 18 relaciones.');
  const expected = new Map(cards.map(card => {const ids = JSON.parse(card.dataset.identifiers); return [ids.candidate_id, ids];}));
  const seen = new Set();
  for (const item of payload.decisions) {
    if (!item || typeof item !== 'object' || Array.isArray(item) || typeof item.candidate_id !== 'string' || typeof item.first_id !== 'string' || typeof item.second_id !== 'string') throw new Error('Hay una relaci\u00f3n con estructura o identificadores inv\u00e1lidos.');
    if (seen.has(item.candidate_id)) throw new Error('Hay un identificador de relaci\u00f3n duplicado.');
    seen.add(item.candidate_id);
    const ids = expected.get(item.candidate_id);
    if (!ids || item.first_id !== ids.first_id || item.second_id !== ids.second_id) throw new Error('Hay identificadores desconocidos o que no coinciden con la pareja.');
    if (typeof item.decision !== 'string' || !allowed.has(item.decision) || typeof item.fecha !== 'string' || !validDate(item.fecha) || typeof item.observaciones !== 'string') throw new Error('Hay una decisi\u00f3n, fecha u observaci\u00f3n inv\u00e1lida.');
  }
  return new Map(payload.decisions.map(item => [item.candidate_id, item]));
}
cards.forEach(card => card.addEventListener('input', updateCounter));
updateCounter();
document.querySelector('#import').addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', async () => {
  const file = fileInput.files[0];
  fileInput.value = '';
  if (!file) return;
  try {
    let payload;
    try { payload = JSON.parse(await file.text()); } catch (_) { throw new Error('No se pudo leer el JSON: compruebe que el archivo tenga un formato v\u00e1lido.'); }
    const imported = validatePayload(payload);
    if (currentDecisions().some(item => item.decision !== 'pendiente_de_revision' || item.fecha || item.observaciones) && !window.confirm('La importaci\u00f3n reemplazar\u00e1 las decisiones, fechas y observaciones actuales. \u00bfDesea continuar?')) {
      status.textContent = 'Importaci\u00f3n cancelada; se conserv\u00f3 la revisi\u00f3n actual.';
      return;
    }
    cards.forEach(card => {
      const item = imported.get(JSON.parse(card.dataset.identifiers).candidate_id);
      card.querySelector('.decision').value = item.decision;
      card.querySelector('.date').value = item.fecha;
      card.querySelector('.observations').value = item.observaciones;
    });
    updateCounter();
    const reviewed = payload.decisions.filter(item => item.decision !== 'pendiente_de_revision').length;
    status.textContent = `Importaci\u00f3n completada: ${reviewed} decisiones revisadas recuperadas de ${cards.length} relaciones.`;
  } catch (error) { status.textContent = `No se import\u00f3 el archivo. ${error.message}`; }
});
document.querySelector('#export').addEventListener('click', () => {const payload = {schema_version:1, tipo:'propuestas_humanas_no_aplicadas', decisions:currentDecisions()}; const blob = new Blob([JSON.stringify(payload,null,2)+'\\n'],{type:'application/json'}); const url=URL.createObjectURL(blob); const link=document.createElement('a'); link.href=url; link.download='solanumia-relaciones-propuestas.json'; link.click(); setTimeout(()=>URL.revokeObjectURL(url),1000); status.textContent='Descarga solicitada. Compruebe el archivo en Descargas.';});
</script></body></html>'''
    OUTPUT.write_text(page, encoding="utf-8", newline="\n")
    print(f"{len(ids)} relaciones; {sum('test/' in x for x in ids)} con test/; visor: {OUTPUT}")


if __name__ == "__main__":
    build()
