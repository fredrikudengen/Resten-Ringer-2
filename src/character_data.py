# Tegningene til figuren ligger i assets/sprites/player/<navn med små bokstaver>/.
#
#   shoulder : skulderen i kroppsspriten (kildepiksler fra øverste venstre hjørne, vendt mot høyre)
#   arms     : én per tegnet arm-PNG, arm/<våpen>.png, der <våpen> er Gun.sound_name
#              (pistol, shotgun, machine_gun, machine_pistol, sniper). pivot = festet i skulderen, muzzle = munningen,
#              begge i kildepiksler fra øverste venstre hjørne. Våpen uten egen arm bruker "pistol".
#              Tohåndsvåpen med "trigger" og "fore" (holdepunktene) har bare våpen og hender i PNG-en:
#              pivot festes i aksen på brystet, og koden tegner ermene. trigger_hand = (x, y, bredde, høyde)
#              rundt avtrekkerhånda, som tegnes øverst.
#   two_handed : for slike våpen: aksen og skuldrene (venstre, høyre) i kroppsspriten, og ermet:
#                (farge, stripe, 1 = stripen nederst (skygge) eller -1 = øverst (lys))
#
# Figurer uten "arms" har ingen egne tegninger ennå og låner Fredriks.
CHARACTERS: list[dict] = [
    {
        'name':          'Fredrik',
        'description':   "Lorem ipsum",
        'color':         (100, 180, 255),
        'max_health':    100,
        'speed':         9,
        'size':          (96, 96),
        'gun':           'Pistol',
        'dash_cooldown': 1300,
        'dash_speed':    8,
        'shoulder':      (21, 17),
        'arms': {
            'pistol': {'pivot': (0, 5), 'muzzle': (17, 1)},
            'sniper': {'pivot': (5, 7), 'muzzle': (24, 4), 'trigger': (6, 6), 'fore': (14, 6),
                       'trigger_hand': (6, 5, 2, 2)},
        },
        'two_handed': {'axis': (16, 19), 'shoulders': ((11, 17), (21, 17)), 'sleeve': ('#ecece6', '#bec0c6', 1)},
    },
    {
        'name':          'Johanne',
        'description':   "Lorem ipsum",
        'color':         (180, 100, 255),
        'max_health':    80,
        'health':        'max_health',
        'speed':         9,
        'size':          (96, 96),
        'dash_speed':    10,
        'gun':           'MachinePistol',
        'dash_cooldown': 1000,
    },
    {
        'name':          'Jonathan',
        'description':   "Lorem ipsum",
        'color':         (255, 160, 60),
        'max_health':    120,
        'health':        'max_health',
        'speed':         6,
        'size':          (96, 96),
        'dash_speed':    9,
        'gun':           'Shotgun',
        'dash_cooldown': 1800,
    },
    {
        'name':          'Leila',
        'description':   "Lorem ipsum",
        'color':         (80, 220, 160),
        'max_health':    80,
        'health':        'max_health',
        'dash_speed':    8,
        'speed':         7,
        'size':          (96, 96),
        'gun':           'SniperRifle',
        'dash_cooldown': 1600,
        'shoulder':      (23, 19),
        'arms': {
            'pistol': {'pivot': (0, 5), 'muzzle': (16, 1)},
            'sniper': {'pivot': (5, 7), 'muzzle': (24, 4), 'trigger': (6, 6), 'fore': (14, 6),
                       'trigger_hand': (6, 5, 2, 2)},
        },
        'two_handed': {'axis': (17, 21), 'shoulders': ((12, 19), (22, 19)), 'sleeve': ('#8b3c08', '#95511e', -1)},
    },
]
