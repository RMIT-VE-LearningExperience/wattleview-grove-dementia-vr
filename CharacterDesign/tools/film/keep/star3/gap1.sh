cd /path/to/CharacterDesign/garments; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python
echo OLD; $PY men2/gap.py gardener enzo ../motion/data/live_G.json gardener/work/Enzo_Shirt.npz gardener/work/Enzo_Apron.npz; echo NEW; $PY men2/gap.py gardener enzo ../motion/data/live_G.json gardener/work_m/Enzo_Shirt.npz gardener/work/Enzo_Apron.npz
