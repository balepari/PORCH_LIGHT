# Lista componenti

Prezzi e scorte raccolti il 28/12/2026 da pagine dei negozi e motori di ricerca:
possono essere vecchi di giorni o mesi, ricontrollali nel carrello. Dove non indicato, i prezzi
sono DigiKey in dollari, per pezzo singolo, IVA e spedizione escluse.
**(s)** = stima, prezzo non trovato. **(nv)** = disponibilita' non verificata.

## Comuni alle due versioni

| Rif. | Qta | Componente | Codice | Prezzo | Totale | Scorte |
|---|---|---|---|---|---|---|
| U1 | 1 | Waveshare RP2040-Zero senza header | 20187 | gia' in casa | 0 | (ricambio: 4,90 EUR BerryBase) |
| U2 | 1 | 74AHCT125 SOIC-14 | [SN74AHCT125DR](https://www.oemstrade.com/search/sn74ahct125dr) | 0,52 | 0,52 | 2.079 |
| F1, F2 | 2 | Portafusibile Schurter OGN-SMD | [0031.8221](https://www.digikey.com/en/products/detail/schurter-inc/0031.8221/486-1260-ND/669927) | 1,96 | 3,92 | oltre 20.000 |
| per F1, F2 | 2 | Fusibile 5x20 T2A 250 V | [0218002.HXP](https://www.digikey.com/en/products/detail/littelfuse-inc/0218002-HXP/777136) | 1,73 | 3,46 | nv; TME oltre 3.000 |
| J2, J3 | 2 | Phoenix PTSM 0,5/3-2,5-V SMD | [1771101](https://www.digikey.com/en/products/detail/phoenix-contact/1771101/277-2073-1-ND/2192483) | 1,00 (s) | 2,00 (s) | 17.615 |
| J4 | 1 | Phoenix PTSM 0,5/8-2,5-V SMD | [1771156](https://www.digikey.com/en/products/detail/phoenix-contact/1771156/2192459) | 2,00 (s) | 2,00 (s) | 1.884 |
| J5 | 1 | Phoenix PTSM 0,5/4-2,5-V SMD | [1771114](https://www.digikey.com/en/products/detail/phoenix-contact/1771114/2192455) | 1,12 | 1,12 | 8.221 |
| J6 | 1 | Phoenix PTSM 0,5/6-2,5-V SMD | [1771130](https://www.digikey.com/en/products/detail/phoenix-contact/1771130/2192457) | 1,58 | 1,58 | 1.937 |
| JP3 | 1 | Pin header SMD 1x2, 2,54 mm | [TSM-102-01-L-SV](https://www.digikey.com/en/products/detail/samtec-inc/TSM-102-01-L-SV/SAM8979-ND/2685520) | 0,32 | 0,32 | 14.281 |
| per JP3 | 1 | Ponticello 2,54 mm | generico | 0,10 (s) | 0,10 (s) | nv |
| C1 | 1 | Elettrolitico SMD 1000 uF 10 V, 10x10,2 mm | [EEE-FK1A102P](https://www.digikey.com/en/products/base-product/panasonic-electronic-components/10/EEE-FK/609652) | 1,28 | 1,28 | 14.474 |
| C2 | 1 | 100 nF 50 V X7R 0805 | CC0805KRX7R9BB104 | 0,10 (s) | 0,10 (s) | nv |
| R1, R2 | 2 | 330 ohm 1206 | [RC1206FR-07330RL](https://www.findchips.com/search/rc1206fr-07330rl) | 0,10 | 0,20 | dati discordi |
| | | **Totale scheda, parte comune** | | | **circa 17 USD** | |

Fuori dalla scheda:

| Qta | Componente | Prezzo | Disponibilita' |
|---|---|---|---|
| 1 rotolo da 5 m | [BTF-LIGHTING SK6812 RGB + Cool White, 5 V, 60 LED/m, IP30](https://www.amazon.it/dp/B01N49DSC1) (ne servono 2,1 m) | 66,99 EUR IVA inclusa | nv |
| 5 (9 con i cassetti) | Contatto reed MC-38 "NC" con magnete, es. [confezione da 10](https://www.amazon.it/dp/B09KV4SYWY) | non trovato | nv |
| q.b. | Cavo 0,5 mm2 (5 V, GND) e 0,22 mm2 (dati, reed) | non cercato | - |

**Bianco:** un annuncio dello stesso articolo (Amazon.se) riporta 6000-7000 K, altri
annunci BTF 6000-6500 K. Chiedi conferma al venditore: il limite e' 6500 K.

## Solo `main` (alimentatore 5 V esterno)

| Rif. | Qta | Componente | Codice | Prezzo | Scorte |
|---|---|---|---|---|---|
| J1 | 1 | Phoenix PTSM 0,5/2-2,5-V SMD | [1771091](https://www.trustedparts.com/en/part/phoenix/1771091) | 0,87 | 7.189 |
| - | 1 | Mean Well 5 V 5 A | [GST40A05-P1J](https://www.digikey.com/en/products/detail/mean-well-usa-inc/GST40A05-P1J/1866-2138-ND/7703701) | 17,90 | 371 |
| - | 1 | Cavo di rete IEC C13 (di solito non compreso) | generico | non cercato | - |
| - | 1 | Presa volante 5,5x2,1 mm, da almeno 5 A, per collegare l'alimentatore a J1 | generico | non cercato | - |
| - | 5 | PCB 100x60 mm | [JLCPCB](https://pcblib.org/compare/jlcpcb-vs-pcbway) | circa 4 per 5 pezzi | su ordinazione |

**Totale scheda + alimentatore: circa 35 USD**, piu' PCB, strip, reed e cavi.

## Solo `variante-230v` (alimentatore a bordo)

| Rif. | Qta | Componente | Codice | Prezzo | Scorte |
|---|---|---|---|---|---|
| U3 | 1 | Mean Well 5 V 6 A da circuito stampato, **non ST** | [IRM-30-5](https://www.digikey.com/en/products/detail/mean-well-usa-inc/IRM-30-5/7704672) | 12,90 | 844 |
| | | in alternativa in Italia | [AlimentatoriShop](https://www.alimentatorishop.com/alimentatori-automazione-industriale/irm-30-5) | 20,67 EUR IVA inclusa | 251 |
| F3 | 1 | Portafusibile chiuso Schurter FPG4 (cappuccio probabilmente compreso) | [3101.0045](https://www.digikey.com/en/products/detail/schurter-inc/3101-0045/1522959) | 5,95 | oltre 1.700 |
| per F3 | 1 | Fusibile ceramico 5x20 T1AH250V | [0215001.MXP](https://www.digikey.com/en/products/detail/littelfuse-inc/0215001-MXP/777431) | 2,35 | 4.109 |
| J7 | 1 | Morsetto a vite 2 poli, passo 10 mm | [RS PRO 897-0963](https://uk.rs-online.com/web/p/pluggable-terminal-blocks/8970963) (RS, confezione da 10) | 1,10 EUR | circa 1.200 (dato di fine 2025) |
| | | lo stesso pezzo da Farnell | [CamdenBoss CTB0202/2](https://uk.farnell.com/camdenboss/ctb0202-2/terminal-block-wire-to-brd-2pos/dp/2493619) (minimo 10) | 0,47 GBP | 303 |
| - | 1 | Scatola V-0, 150x221x63,5 mm esterni | [Hammond 1591XXFBK](https://octopart.com/part/hammond/1591XXFBK) | 12,35 | nv |
| - | 1 | Cavo 2x0,75 mm2 con spina, fermacavo, distanziali in nylon, foglio isolante | generico | non cercato | - |
| - | 5 | PCB 100x118 mm (oltre i 100x100 della tariffa base) | JLCPCB | da circa 9 per 5 pezzi (s) | su ordinazione |

**Totale scheda + alimentatore: circa 39 USD, circa 51 con la scatola**, piu' PCB,
strip, reed e cavi.

La spedizione dei PCB e' stimata tra 8 e 25 USD per entrambe le versioni.
Prendi qualche fusibile di scorta: non e' conteggiato.
