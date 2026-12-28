#!/usr/bin/env bash
# Rigenera schema, footprint, PCB e Gerber in hardware/tools/out e li controlla.
# Non tocca i file in hardware/: vanno copiati a mano dopo averli guardati.
# Serve KiCad 10 su Windows, da Git Bash:  bash hardware/tools/genera.sh
set -eu
cd "$(dirname "$0")"
KI="$(cygpath -m "$LOCALAPPDATA")/Programs/KiCad/10.0"
CLI="$KI/bin/kicad-cli.exe"; PY="$KI/bin/python.exe"
O="$(pwd -W)/out"; N="$O/porch_light"; mkdir -p "$O/cfg/10.0" "$O/gerber"
# configurazione KiCad separata, con le sole librerie standard
cp "$KI/share/kicad/template/sym-lib-table" "$KI/share/kicad/template/fp-lib-table" "$O/cfg/10.0/"
export KICAD_CONFIG_HOME="$O/cfg" KICAD10_SYMBOL_DIR="$KI/share/kicad/symbols"
export KICAD10_FOOTPRINT_DIR="$KI/share/kicad/footprints" KICAD10_3DMODEL_DIR="$KI/share/kicad/3dmodels"
export PYTHONDONTWRITEBYTECODE=1

"$PY" gen_schema.py "$O"
"$PY" gen_footprint.py "$O"
cp ../porch_light.kicad_pro ../porch_light.kicad_dru "$O/"     # regole e impostazioni del progetto
"$CLI" sch upgrade --force "$N.kicad_sch" >/dev/null
"$CLI" sym upgrade --force "$N.kicad_sym" >/dev/null
# i comandi che non dipendono l'uno dall'altro girano insieme; se uno fallisce lo script si ferma
pids=(); par(){ "$@" & pids+=($!); }; attendi(){ for p in "${pids[@]}"; do wait "$p"; done; pids=(); }
par "$CLI" sch erc --severity-all -o "$O/erc.rpt" "$N.kicad_sch"
par "$CLI" sch export netlist --format kicadxml -o "$O/net.xml" "$N.kicad_sch"
par "$CLI" sch export pdf -o "$N.pdf" "$N.kicad_sch"
attendi

"$PY" gen_pcb.py "$O" "$N.kicad_pcb" 0
"$CLI" pcb drc --schematic-parity --severity-all --refill-zones --save-board -o "$O/drc.rpt" "$N.kicad_pcb"
par "$PY" controlla_angoli.py "$N.kicad_pcb"
par "$PY" controlla_230v.py "$N.kicad_pcb"
par "$CLI" pcb export gerbers --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.SilkS,B.SilkS,Edge.Cuts -o "$O/gerber/" "$N.kicad_pcb"
par "$CLI" pcb export drill --excellon-separate-th -o "$O/gerber/" "$N.kicad_pcb"
par "$CLI" pcb render --side top -w 1400 --height 1600 -o "${N}_pcb.png" "$N.kicad_pcb"
attendi
echo "Fatto: $O"
