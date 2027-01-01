# Pravidla projektu

Uživatelka píše česky, odpovídej česky.

## Když napíše „udělej video [text]“

1. Nejdřív si celý text přečti a ujasni si, co v něm chce.
2. Než začneš tvořit, najdi na internetu inspiraci: obrázky i 3D modely. U modelů si prohlédni geometrii, ne jen náhledy.
   Osvědčený zdroj dostupný z cloudu: sbírka Objaverse na huggingface.co (`allenai/objaverse`, kategorie v `lvis-annotations.json.gz`).
   Pojmy pro záběry, světlo, pohyb a zvuk hledej na https://promptingatlas.com (obory cinematography, animation, sound-design, graphics; zdarma, nekopírovat hromadně).
3. Podle předloh vymodeluj vlastní low-poly modely ve stylu postav (Jarpos, Marmodl, Arnymod v `postavy/`).
4. Když se ti něco nezdá nebo nevíš, zeptej se.

## Vzhled záběrů: PS2 styl

Postavy (Jarpos, Marmodl, Arnymod) se nemění: bere se hotový model z `postavy/`. Kolem nich je svět v PS2 stylu s těmito 12 efekty, všechny jsou v `studio3d/styl_ps2.js`:

1. měkké stabilní stíny od nízkého slunce, 2. jemné AO v trávě, rozích a u pat rostlin, 3. šum země ve třech velikostech a rozbité okraje cesty, 4. zrcadlení řeky v poloviční velikosti ohýbané vlnkami, 5. mapa drsnosti na každém povrchu, 6. normálová mapa na dlažbě (bez další geometrie), 7. záře jen u lamp a velmi jasných věcí, 8. kaustika na dně, s hloubkou slábne, 9. prosvítání listů a trávy proti slunci, 10. tenký teplý obrys hrdinů na straně slunce, 11. mlha v dálce v barvě oblohy, popředí čisté, 12. filmové tónování ACES.

Nový záběr: zkopíruj složku `studio3d/`, v `scena.js` uprav svět a pole `zabery` (délka a funkce času) a v `index.html` nastav `data-duration` na součet délek. Formát je 1080×1920, 30 fps. Vše musí záviset jen na čase `t` (žádné `Math.random`, `Date.now`).

## Nástroje pro videa

- `tools/hyperframes.sh` (HyperFrames, HTML → MP4): spouštěj ze složky videa, například `../tools/hyperframes.sh check`, `snapshot --at 1,5`, `render -o renders/video.mp4 -f 30 --quiet`. Dovednosti `hyperframes*`, `media-use` jsou v `.claude/skills/`.
- `studio3d/assets/three/`: three.js uložené lokálně, CDN není z cloudu dostupné.
- `tools/muse.sh hledej <slovo>` prohledá 3 493 dovedností Muse, `tools/muse.sh cti <název> [prevzato]` jednu vypíše. Převzaté dovednosti se do repozitáře neukládají: je veřejný a většina z nich nemá uvedenou licenci.
