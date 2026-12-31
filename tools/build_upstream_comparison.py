#!/usr/bin/env python3
"""Record the lawful upstream visual-comparison boundary.

The stricter owner boundary for this round allows upstream source/constants under
MIT, but not sourcing or redistributing protected musical artwork, lyrics or
recording imagery. Public upstream screenshot assets contain such imagery, so
this script intentionally does not open, copy, montage or pixel-compare them.
It emits machine-readable provenance and the source-level geometry facts used
for the native Spotiblood screenshot comparison instead.
"""
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'docs'/'manual-close'

def main():
    data={
        'upstream_reference':'pinned crmne/spotifast 2463f0208de7d80ff35203d95e1f795bebedb42a source and MIT license only',
        'runtime_pairing':'BLOCKED: upstream Linux build requires absent system libpipewire-0.3 development files and owner approval is required before installing system packages',
        'protected_content_boundary':'upstream published screenshot assets are not opened, copied, montaged or redistributed in this round because they contain real musical artwork/lyrics imagery outside the approved synthetic-content boundary',
        'native_spotiblood_comparison':'use responsive-theme-montage.png plus width-*-dark/light-home.png genuine native fixture captures at 320/768/1280/1440/1920 in both themes',
        'source_level_geometry_anchors':[
            {'anchor':'src/ui/widgets.rs','facts':['CARD_WIDTH=172.0','CARD_ART=148.0','CARD_GAP=14.0','horizontal card spacing=7.0','card shell radius theme::RADIUS=8','non-artist cover radius=6','artist covers circular','card shell fill painted only when hovered']},
            {'anchor':'src/ui/home.rs','facts':['quick tile height=60.0','quick tile count=8','columns=floor(available/300).clamp(2,4)','shelf arrows=32px with 8px inset','partial overflow and horizontal drag/wheel behavior']},
        ],
        'montage':None,
    }
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'upstream-comparison.json').write_text(json.dumps(data,indent=2)+'\n')
    print(OUT/'upstream-comparison.json')
if __name__=='__main__':main()
