// En qué anda cada quien: qué gestos le salen según quién es, dónde está y qué lleva.
import { SENTADOS, type Accion, type NombreGesto } from './gestos.ts';
import type { Quien } from './gente.ts';

export type Hacer = 'espera' | 'bus' | 'charla' | 'contempla' | 'reza' | 'atiende' | 'vende' | 'publico' | 'foto' | 'guia' | 'lee' | 'musica' | 'barre' | 'palomas' | 'vigila' | 'baranda' | 'mesa' | 'saluda' | 'agachado' | 'pinta';
/** Ya traen el bolso en la mano derecha: hacen todo con la izquierda. */
export const CARGA = new Set<Quien>(['ejecutiva', 'abuela']);
type Libreto = NombreGesto[];
/** Cada libreto usa una sola cosa de mano; `suerte` escoge cuál le toca a cada quien. */
const ESPERA: Libreto[] = [['bolsillos', 'descanso', 'reloj'], ['cruzado', 'descanso', 'cruzado'], ['celular', 'celular_dos'], ['media_jarra', 'cruzado', 'descanso'], ['tinto', 'tinto_bolsillo'], ['llamada'], ['frio', 'bolsillos', 'cruzado'], ['bolsillos', 'cruzado']];
const PROPIO: Partial<Record<Quien, Libreto[]>> = {
  abuelo: [['manos_atras', 'descanso'], ['baston'], ['lee'], ['bolsillos', 'manos_atras'], ['tinto', 'tinto_bolsillo']], campesino: [['jarra', 'descanso', 'cruzado'], ['manos_atras', 'jarra'], ['baston'], ['tinto', 'tinto_bolsillo']],
  senora: [['bolsa'], ['cruzado', 'media_jarra'], ['jarra', 'cruzado'], ['celular'], ['tinto']], abuela: [['cruzado', 'descanso'], ['media_jarra', 'descanso'], ['bolsillos', 'descanso']], madre: [['descanso', 'media_jarra'], ['celular', 'celular'], ['descanso', 'reloj']],
  ejecutiva: [['celular', 'celular'], ['llamada'], ['tinto_bolsillo'], ['reloj', 'descanso']], oficinista: [['tinto', 'tinto_bolsillo'], ['llamada'], ['celular', 'celular_dos'], ['bolsillos', 'reloj'], ['cruzado', 'bolsillos']],
  colegial: [['anda_tirante', 'descanso'], ['celular_dos', 'celular'], ['bolsillos', 'risa'], ['come']], colegiala: [['anda_tirante', 'descanso'], ['celular_dos', 'celular'], ['cruzado', 'risa'], ['come']], estudiante: [['celular_dos', 'celular'], ['anda_tirante', 'bolsillos'], ['bolsillos', 'descanso'], ['tinto', 'tinto_bolsillo'], ['cruzado', 'descanso']],
  celador: [['manos_atras', 'jarra', 'manos_atras'], ['jarra', 'cruzado'], ['llamada'], ['tinto', 'tinto_bolsillo']], vendedora: [['jarra', 'cruzado', 'pregona'], ['pregona', 'ofrece', 'jarra']], obrero: [['jarra', 'cruzado', 'descanso'], ['tinto', 'tinto_bolsillo'], ['come'], ['bolsillos', 'jarra']],
  domiciliario: [['celular', 'celular_dos'], ['celular'], ['jarra', 'reloj']], reciclador: [['jarra', 'descanso'], ['tinto', 'tinto_bolsillo'], ['bolsillos', 'cruzado']], deportista: [['jarra', 'descanso'], ['reloj', 'jarra']], hincha: [['bolsillos', 'cruzado', 'risa'], ['celular', 'celular_dos'], ['come']], roquero: [['bolsillos', 'cruzado'], ['cruzado', 'descanso'], ['tinto_bolsillo']], cuentero: [['cuenta', 'charla_dos']],
};
const CHARLA: Libreto[] = [['charla', 'escucha', 'charla_dos', 'bolsillos'], ['cruzado', 'charla_dos', 'risa', 'escucha'], ['charla', 'risa', 'bolsillos', 'charla'], ['tinto_bolsillo', 'tinto'], ['charla_dos', 'jarra', 'escucha', 'risa'], ['bolsillos', 'risa', 'charla']];
const DE_PIE: Record<Exclude<Hacer, 'espera' | 'mesa'>, Libreto[]> = {
  bus: [['asoma', 'bolsillos', 'asoma', 'reloj'], ['para_bus', 'asoma', 'descanso'], ['celular', 'celular_dos'], ['cruzado', 'asoma'], ['reloj', 'asoma', 'bolsillos']], charla: CHARLA, contempla: [['contempla', 'piensa', 'contempla'], ['contempla', 'senala', 'cruzado'], ['foto'], ['cruzado', 'contempla', 'piensa'], ['piensa', 'bolsillos', 'contempla'], ['piensa', 'descanso', 'piensa']], reza: [['reza'], ['reza', 'contempla'], ['reza', 'cruzado']],
  atiende: [['atiende'], ['atiende', 'atiende', 'jarra']], vende: [['pregona', 'ofrece', 'atiende', 'jarra'], ['ofrece', 'atiende', 'pregona']], publico: [['aplaude', 'cruzado', 'risa', 'escucha'], ['cruzado', 'risa', 'bolsillos'], ['foto'], ['escucha', 'risa', 'aplaude']], foto: [['foto']], guia: [['senala', 'charla_dos', 'cuenta']], lee: [['lee']], musica: [['tiple']], barre: [['barre']], palomas: [['palomas', 'palomas', 'contempla']], vigila: [['manos_atras', 'jarra', 'cruzado'], ['manos_atras', 'manos_atras', 'reloj']], baranda: [['baranda'], ['baranda', 'baranda', 'senala'], ['foto']], saluda: [['saluda', 'descanso']], agachado: [['agachado']], pinta: [['pinta', 'pinta', 'pinta'], ['pinta', 'contempla', 'pinta'], ['pinta', 'pinta', 'jarra']],
};
const SENTADO: Libreto[] = [['sentado', 'sentado_cruza'], ['sentado_codos', 'sentado'], ['sentado_celular'], ['sentado_cruza', 'sentado_estira'], ['sentado_tinto'], ['sentado_estira', 'sentado_codos'], ['sentado_lee'], ['sentado_libro']], SENTADO_ASI: Partial<Record<Hacer, Libreto[]>> = {
  charla: [['sentado_charla', 'sentado', 'sentado_charla'], ['sentado_cruza', 'sentado_charla'], ['sentado_charla', 'sentado_codos'], ['sentado_tinto']], mesa: [['sentado_mesa'], ['sentado_charla', 'sentado_charla', 'sentado'], ['sentado_mesa'], ['sentado_celular']], reza: [['sentado_reza'], ['sentado_reza', 'sentado'], ['sentado', 'sentado_reza']], publico: [['sentado_aplaude', 'sentado', 'sentado_codos'], ['sentado_codos', 'sentado_charla'], ['sentado', 'sentado_cruza', 'sentado_aplaude']], lee: [['sentado_lee'], ['sentado_libro']], contempla: [['sentado', 'sentado_cruza'], ['sentado_codos', 'sentado']],
};
/** En gradas bajas las rodillas quedan altas: nada de manos sobre el muslo ni pierna cruzada. */
export const EN_GRADA: Libreto[] = [['sentado_rodillas'], ['sentado_rodillas', 'sentado_aplaude'], ['sentado_rodillas', 'sentado_celular']];
/** Con falda no se sientan de pierna cruzada ni abierta. */
const CON_FALDA = new Set<Quien>(['senora', 'abuela', 'colegiala']), RUANA = new Set<Quien>(['abuelo', 'campesino']), HECHAS = new Map<string, Accion>();
const uno = <T>(l: T[], k: number) => l[Math.min(l.length - 1, Math.floor(k * l.length))];
/** Qué hace alguien que no camina. `pose` es la de siempre: 1 cuenta, 2 sentado, 3 conversa. */
export function haciendo(quien: Quien, pose: number, hace: Hacer | undefined, suerte: number): Accion {
  const sentado = pose === 2, listas = pose === 1 ? [['cuenta'] as Libreto] : sentado ? (SENTADO_ASI[hace ?? 'espera'] ?? SENTADO) : pose === 3 && !hace ? CHARLA : hace && hace !== 'espera' && hace !== 'mesa' ? DE_PIE[hace] : (PROPIO[quien] ?? ESPERA); let k = uno(listas.map((_, i) => i), suerte);
  // Con ruana o con bebé al pecho, nada que obligue a cruzar los brazos encima; con ruana tampoco se ven las manos atrás, que le atraviesan el paño.
  const ruana = RUANA.has(quien); if (ruana || quien === 'madre') for (let i = 0; i < listas.length && listas[k].some((g) => g === 'cruzado' || (ruana && (g === 'manos_atras' || g === 'contempla'))); i++) k = (k + 1) % listas.length;
  const falda = sentado && CON_FALDA.has(quien), zurdo = CARGA.has(quien) || (suerte * 37) % 1 < 0.14, id = `${sentado ? 's' : pose === 1 ? 'c' : pose === 3 && !hace ? 'v' : 'p'} ${hace ?? ''} ${listas === PROPIO[quien] ? quien : ''} ${k} ${zurdo} ${falda}`; let a = HECHAS.get(id);
  if (!a) HECHAS.set(id, (a = { lista: listas[k], zurdo, cambia: pose === 3 || hace === 'charla' ? 9 : 19, ...(falda ? { piernas: SENTADOS[0] } : {}) })); return a;
}

const SOLO: Accion['anda'] = undefined, PASO: (Accion['anda'])[] = [SOLO, SOLO, SOLO, SOLO, 'anda_bolsillos', 'anda_bolsillos', 'anda_celular', 'anda_celular', 'anda_llamada', 'anda_tinto', 'anda_abrazado', 'anda_bolsa'];
const PASO_PROPIO: Partial<Record<Quien, (Accion['anda'])[]>> = {
  estudiante: [SOLO, SOLO, 'anda_tirante', 'anda_un_tirante', 'anda_celular', 'anda_bolsillos', 'anda_tinto'], colegial: [SOLO, 'anda_tirante', 'anda_tirante', 'anda_un_tirante', 'anda_celular'], colegiala: [SOLO, 'anda_tirante', 'anda_tirante', 'anda_un_tirante', 'anda_celular'], domiciliario: [SOLO, 'anda_celular', 'anda_celular', 'anda_tirante'], reciclador: [SOLO, SOLO, 'anda_bolsillos'],
  abuelo: ['anda_atras', 'anda_atras', 'anda_baston', 'anda_baston', SOLO], campesino: [SOLO, 'anda_atras', 'anda_baston'], abuela: [SOLO], ejecutiva: [SOLO], senora: ['anda_bolsa', 'anda_bolsa', SOLO, SOLO, 'anda_celular'], madre: [SOLO, SOLO, 'anda_bolsa'], celador: [SOLO, 'anda_atras', 'anda_bolsillos'], obrero: [SOLO, SOLO, 'anda_bolsillos', 'anda_tinto'], oficinista: [SOLO, SOLO, 'anda_celular', 'anda_llamada', 'anda_bolsillos', 'anda_tinto'], deportista: [SOLO], rapera: [SOLO, 'anda_celular', 'anda_bolsillos', 'anda_bolsillos'], roquero: [SOLO, 'anda_bolsillos', 'anda_bolsillos'],
};
/** Cómo camina, y qué hace cuando se detiene un momento. `lazo`: lleva perros. */
export function andando(quien: Quien, suerte: number, lazo: boolean): Accion {
  const anda = lazo ? undefined : uno(PASO_PROPIO[quien] ?? PASO, suerte), para: Libreto = anda === 'anda_celular' ? ['celular'] : anda === 'anda_llamada' ? ['llamada'] : anda === 'anda_tinto' ? ['tinto_bolsillo'] : anda === 'anda_baston' ? ['baston'] : anda === 'anda_bolsa' ? ['bolsa'] : anda === 'anda_atras' ? ['manos_atras'] : ['descanso', 'reloj', 'bolsillos', 'media_jarra', 'descanso'], id = `anda ${anda} ${CARGA.has(quien)}`; let a = HECHAS.get(id);
  if (!a) HECHAS.set(id, (a = { lista: para, anda, cambia: 17, zurdo: CARGA.has(quien) })); return a;
}
