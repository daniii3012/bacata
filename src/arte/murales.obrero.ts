// Hilo aparte que pinta los murales del Distrito Graffiti y devuelve el lienzo terminado.
import letra from '@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2?url';
import { pintarMuros } from './murales.ts';

const hilo = self as unknown as { fonts: FontFaceSet; postMessage(m: unknown, t: Transferable[]): void };
const fuente = new FontFace('Archivo Variable', `url(${letra})`, { weight: '100 900' });
const pintar = () => { const listo = pintarMuros().transferToImageBitmap(); hilo.postMessage(listo, [listo]); };
// Sin la fuente se pinta con la del sistema.
fuente.load().then((f) => { hilo.fonts.add(f); }).catch(() => undefined).then(pintar);
