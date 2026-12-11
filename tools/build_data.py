#!/usr/bin/python3
# Build site/data/data.json for the TPA X landing page.
# PREVIEW SNAPSHOT: the award sheet values below were read from TPAX_Award_Data on 2026-11-20 (8 men's votes, 1 women's); updated by hand with each ballot since (2026-11-24: 15 men's, 4 women's).
# The live version will be generated from the sheet's Web tab at each go-live; the shape of the file stays the same.
import csv, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HIST = '/Users/tomislav/Library/CloudStorage/GoogleDrive-tomo@kometodesign.com/My Drive/TPA X/03_Data/TPAX_Total7_History.csv'
# launchd can't read Google Drive (macOS privacy): fall back to the local mirror (refreshed whenever Drive is readable)
try:
    import shutil; shutil.copy2(HIST, os.path.join(ROOT, 'tools', '_mirror', 'TPAX_Total7_History.csv'))
except Exception:
    HIST = os.path.join(ROOT, 'tools', '_mirror', 'TPAX_Total7_History.csv')
IMG = os.path.join(ROOT, 'site', 'img')
# per-file fingerprints for the page's asset URLs (?v=...): only a changed file is downloaded again.
# Keyed by path without extension; a master's web copies (.webp, players/m|s/) share its key. Bump SALT when build_img's settings change.
SALT = 'webp1'
def fingerprints():
    import hashlib
    out, have = {}, set()
    def fp(path): return hashlib.sha1(open(path, 'rb').read() + SALT.encode()).hexdigest()[:7]
    for d, _, files in os.walk(IMG):
        for f in sorted(files):
            if f.startswith('.'): continue
            rel = os.path.relpath(os.path.join(d, f), IMG); key, ext = os.path.splitext(rel)
            if ext.lower() == '.webp': continue
            out[key] = fp(os.path.join(d, f)); have.add(key)
    for d, _, files in os.walk(IMG):   # web-only files (no master): their own content
        for f in sorted(files):
            rel = os.path.relpath(os.path.join(d, f), IMG); key, ext = os.path.splitext(rel)
            if ext.lower() == '.webp' and not key.startswith(('players/m/', 'players/s/')) and key not in have: out[key] = fp(os.path.join(d, f))
    V = os.path.join(ROOT, 'site', 'video')
    for f in sorted(os.listdir(V)) if os.path.isdir(V) else []:
        if not f.startswith('.'): out['video/' + f] = fp(os.path.join(V, f))
    return out

def slug(s): return re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip('-')

# Players sheet: name, nation, 2025/26 club, crest file
PLAYERS = [
    ('Milan Glušac', 'SRB', 'Novi Beograd', 'NoviBeograd.png'), ('Ákos Nagy', 'HUN', 'Ferencváros', 'Ferencvaros.svg'),
    ('Dušan Mandić', 'SRB', 'Ferencváros', 'Ferencvaros.svg'), ('Stylianos Argyropoulos', 'GRE', 'Ferencváros', 'Ferencvaros.svg'),
    ('Krisztián Manhercz', 'HUN', 'Ferencváros', 'Ferencvaros.svg'), ('Strahinja Rašović', 'SRB', 'Radnički Kragujevac', 'RadnickiKragujevac.png'),
    ('Konstantinos Kakaris', 'GRE', 'Olympiacos', 'Olympiacos.png'), ('Dimitrios Skoumpakis', 'GRE', 'Panathinaikos', 'Panathinaikos.svg'),
    ('Álvaro Granados', 'ESP', 'Pro Recco', 'ProRecco.png'), ('Thomas Vernoux', 'FRA', 'CN Marseille', 'Marseille.svg'),
    ('Gergő Zalánki', 'HUN', 'Olympiacos', 'Olympiacos.png'), ('Bernat Sanahuja', 'ESP', 'CN Atlètic-Barceloneta', 'Barceloneta.png'),
    ('Unai Aguirre', 'ESP', 'CN Atlètic-Barceloneta', 'Barceloneta.png'), ('Alberto Munárriz', 'ESP', 'CN Atlètic-Barceloneta', 'Barceloneta.png'),
    ('Konstantinos Genidounias', 'GRE', 'Olympiacos', 'Olympiacos.png'), ('Vince Vigvári', 'HUN', 'CN Atlètic-Barceloneta', 'Barceloneta.png'),
    ('Nikola Jakšić', 'SRB', 'Radnički Kragujevac', 'RadnickiKragujevac.png'), ('Nikola Dedović', 'SRB', 'Radnički Kragujevac', 'RadnickiKragujevac.png'), ('Panagiotis Tzortzatos', 'GRE', 'Olympiacos', 'Olympiacos.png'),
    ('Roger Tahull', 'ESP', 'CN Atlètic-Barceloneta', 'Barceloneta.png'),
    # women for the TEST media juror (preview only): last year's Total 7; clubs left empty rather than guessed
    ('Martina Terré', 'ESP', 'CN Sant Andreu', 'SantAndreu.png'), ('Emily Ausmus', 'USA', 'USC Trojans', 'USC.svg'), ('Paula Leitón', 'ESP', '', ''), ('Simone van de Kraats', 'NED', 'CN Sabadell', 'Sabadell.png'),
    ('Rita Keszthelyi', 'HUN', 'Ferencváros', 'Ferencvaros.svg'), ('Foteini Tricha', 'GRE', 'Olympiacos', 'Olympiacos.png'), ('Bea Ortiz', 'ESP', 'Ferencváros', 'Ferencvaros.svg'),
    # women's ballot 1 (Evangelos Doudesis, 2026-11-20); Ausmus is above. Clubs = 2025/26 (Players sheet)
    ('Diana Khamraeva', 'RUS', 'Burevestnik', ''), ('Eleni Xenaki', 'GRE', 'Vouliagmeni', 'Vouliagmeni.png'), ('Panna Tiba', 'HUN', 'UVSE', 'UVSE.png'),
    ('Rachel Fattal', 'USA', 'NYAC', 'NYAC.png'), ('Krisztina Garda', 'HUN', 'Dunaújváros', 'Dunaujvaros.svg'), ('Tilly Kearns', 'AUS', 'CN Mataró', 'Mataro.svg'),
    # women's ballot 2 (Rita Keszthelyi, 2026-11-22); van de Kraats + Ausmus are above. Clubs = 2025/26 (Euro 2026 media guides, club news)
    ('Boglárka Neszmély', 'HUN', 'Ferencváros', 'Ferencvaros.svg'), ('Abby Andrews', 'AUS', 'Olympiacos', 'Olympiacos.png'),
    ('Kitty-Lynn Joustra', 'NED', 'Vouliagmeni', 'Vouliagmeni.png'), ('Stefania Santa', 'GRE', 'Olympiacos', 'Olympiacos.png'), ('Paula Crespí', 'ESP', 'CN Sabadell', 'Sabadell.png'),
    # women's ballot 3 (Foteini Tricha, 2026-11-22). Neushul: no pro club in 2025/26, NYAC as for Fattal. Halligan: Ekipe Orizzonte (crest = the club site's icon, user OK 11-22)
    ('Ryann Neushul', 'USA', 'NYAC', 'NYAC.png'), ('Bronte Halligan', 'AUS', 'Ekipe Orizzonte', 'Orizzonte.png'), ('Ioanna Stamatopoulou', 'GRE', 'Olympiacos', 'Olympiacos.png'),
    # women's ballot 4 (Simone van de Kraats, 2026-11-23); Ortiz, Terré, Tricha, Ausmus, Neushul, Joustra are above
    ('Jewel Roemer', 'USA', 'CN Mataró', 'Mataro.svg'),
    # women's ballots 5-8 (Ortiz, Aquafeed24, Benczúr, van der Sloot; 2026-11-29). Clubs = 2025/26 (Players sheet)
    ('Elena Ruiz', 'ESP', 'CN Sant Andreu', 'SantAndreu.png'), ('Paula Camús', 'ESP', 'CN Sant Andreu', 'SantAndreu.png'),
    ('Kata Hajdú', 'HUN', 'UVSE', 'UVSE.png'), ('Kamilla Faragó', 'HUN', 'UVSE', 'UVSE.png'), ('Jordan Raney', 'USA', 'Ethnikos Piraeus', 'Ethnikos.png'),
    ('Bente Rogge', 'NED', 'ZV De Zaan', 'DeZaan.png'), ('Ekaterina Prokofyeva', 'RUS', 'KINEF Kirishi', 'KINEF.png'),
    # 2026-12-01 batch (votes 26-31): new names; Makarova's 2025/26 club not confirmed in two sources, left empty
    ('Soma Vogel', 'HUN', 'Ferencváros', 'Ferencvaros.svg'), ('Viktor Rašović', 'SRB', 'Radnički Kragujevac', 'RadnickiKragujevac.png'),
    ('Matteo Iocchi Gratta', 'ITA', 'Pro Recco', 'ProRecco.png'), ('Vasilije Martinović', 'SRB', 'Novi Beograd', 'NoviBeograd.png'), ('Maria Makarova', 'RUS', '', ''), ('Amanda Longan', 'USA', 'NYAC', 'NYAC.png'),
    ('Christina Siouti', 'GRE', 'Olympiacos', 'Olympiacos.png'), ('Unai Biel', 'ESP', 'CN Atlètic-Barceloneta', 'Barceloneta.png'), ('Alessandro Velotto', 'ITA', 'CN Atlètic-Barceloneta', 'Barceloneta.png'),
    ('Laura Aarts', 'NED', 'CN Catalunya', 'Catalunya.png'), ('Maria Myriokefalitaki', 'GRE', 'Olympiacos', 'Olympiacos.png'), ('Nona Pérez', 'ESP', 'CN Sant Andreu', 'SantAndreu.png'), ('Sofia Giustini', 'ITA', 'Rapallo Pallanuoto', 'Rapallo.png'),   # votes 32-39 (sheet Players tab)
    ('Gergő Fekete', 'HUN', 'Ferencváros', 'Ferencvaros.svg'), ('Vasiliki Plevritou', 'GRE', 'Olympiacos', 'Olympiacos.png'),   # votes 40-42
    ('Bella Markoch', 'RUS', '', ''),   # vote 45; 2025/26 club not in the sheet
    ('Siya Yan', 'CHN', '', ''),   # vote 43 (Aznar); no photo yet, club not in the sheet
]
players = {}
for name, nat, club, crest in PLAYERS:
    first, last = name.split(' ', 1)
    pid = slug(last + ' ' + first)
    players[pid] = {'n': name, 'f': first, 'l': last, 'nat': nat, 'club': club, 'crest': crest,
                    'photo': os.path.exists(os.path.join(IMG, 'players', pid + '.jpg'))}

# Ballots + Votes sheets (post order = order on the page; posted/ig are filled at go-live)
# role lines follow the juror posts (Jurors sheet O-S): national team = flag + cover label, club = crest + club label, both = both
def RL(nat=None, cover=None, crest=None, club=None):
    L = []
    if cover: L.append(['flag', nat, cover])
    if club: L.append(['crest', crest, club.strip()])   # a label ending in * has a role note (Jurors: Role note / Role note (web))
    return L
J = lambda jid, name, role, nat, order, picks, tp, lines, note=None, a='m': {
    'id': jid, 'a': a, 'n': name, 'f': name.split(' ')[0], 'l': name.split(' ', 1)[1], 'type': 'Expert', 'role': role, 'nat': nat,
    'order': order, 'posted': None, 'ig': None, 'photo': os.path.exists(os.path.join(IMG, 'jurors', jid + '.jpg')),
    'picks': picks, 'tp': tp, 'lines': lines, 'note': note}
jurors = [   # order = posting order (user 2026-11-22: Savić, Perrone, Doudesis, Tucak, Radović, Vlachos, Bajić, Gojković, Varga, then 10+ unchanged)
    J('savic-dejan', 'Dejan Savić', 'Montenegro head coach', 'MNE', 1,
      # 2026-11-20: user moved Mandić to RD and Nagy to RW
      {'GK': 'glusac-milan', 'LW': 'rasovic-strahinja', 'CF': 'kakaris-konstantinos', 'RW': 'nagy-akos', 'LD': 'manhercz-krisztian', 'CB': 'argyropoulos-stylianos', 'RD': 'mandic-dusan'}, 'RD', RL('MNE', 'Montenegro head coach')),
    J('bajic-zoran', 'Zoran Bajić', 'HAVK Mladost head coach', 'CRO', 7,
      {'GK': 'aguirre-unai', 'LW': 'granados-alvaro', 'CF': 'kakaris-konstantinos', 'RW': 'zalanki-gergo', 'LD': 'vernoux-thomas', 'CB': 'skoumpakis-dimitrios', 'RD': 'sanahuja-bernat'}, 'LD', RL(crest='Mladost.svg', club='HAVK Mladost head coach*'),
      'Coached HAVK Mladost in 2025/26, the season this award covers. Head coach of Novi Beograd from 2026/27.'),
    # 2026-11-23: Germany head coach (from 1 Jan 2026) AND Waspo 98 Hannover head coach, both confirmed by the user after a brief club-only revert
    J('radovic-aleksandar', 'Aleksandar Radović', 'Waspo 98 Hannover head coach', 'GER', 5,
      {'GK': 'aguirre-unai', 'LW': 'vigvari-vince', 'CF': 'kakaris-konstantinos', 'RW': 'mandic-dusan', 'LD': 'argyropoulos-stylianos', 'CB': 'munarriz-alberto', 'RD': 'genidounias-konstantinos'}, 'CB', RL('GER', 'Germany head coach', 'Waspo98Hannover.png', 'Waspo 98 Hannover head coach')),
    J('tucak-ivica', 'Ivica Tucak', 'Croatia head coach', 'CRO', 4,
      {'GK': 'aguirre-unai', 'LW': 'manhercz-krisztian', 'CF': 'kakaris-konstantinos', 'RW': 'mandic-dusan', 'LD': 'vernoux-thomas', 'CB': 'skoumpakis-dimitrios', 'RD': 'sanahuja-bernat'}, 'RW', RL('CRO', 'Croatia head coach')),
    # 2026-11-20: club coach only (Jadran Herceg Novi since Aug 2024); crest = the club burgee cut from its official logo
    J('gojkovic-vladimir', 'Vladimir Gojković', 'Jadran Herceg Novi head coach', 'MNE', 8,
      {'GK': 'aguirre-unai', 'LW': 'manhercz-krisztian', 'CF': 'kakaris-konstantinos', 'RW': 'mandic-dusan', 'LD': 'jaksic-nikola', 'CB': 'skoumpakis-dimitrios', 'RD': 'munarriz-alberto'}, 'CB', RL(crest='JadranHercegNovi.png', club='Jadran Herceg Novi head coach')),
    # 2026-11-20: his Left/Right are from the goalkeeper's view; left-handers Zalánki and Mandić play the right side (user)
    J('vlachos-thodoris', 'Thodoris Vlachos', 'Greece head coach', 'GRE', 6,
      {'GK': 'tzortzatos-panagiotis', 'LW': 'manhercz-krisztian', 'CF': 'kakaris-konstantinos', 'RW': 'zalanki-gergo', 'LD': 'argyropoulos-stylianos', 'CB': 'skoumpakis-dimitrios', 'RD': 'mandic-dusan'}, 'LD', RL('GRE', 'Greece head coach')),
    # 2026-11-20: votes as a past winner; wings per the user (Mandić RW, Manhercz LW)
    J('perrone-felipe', 'Felipe Perrone', 'Total Player 2018', 'ESP', 2,
      {'GK': 'aguirre-unai', 'LW': 'manhercz-krisztian', 'CF': 'tahull-roger', 'RW': 'mandic-dusan', 'LD': 'argyropoulos-stylianos', 'CB': 'skoumpakis-dimitrios', 'RD': 'munarriz-alberto'}, 'LD', RL('ESP', 'Total Player 2018')),
    # 2026-11-20: votes as a past winner (Total Player 2019); he gave RD (Mandić) and LD (Argyropoulos, MVP), wings placed as before
    J('varga-denes', 'Dénes Varga', 'Total Player 2019', 'HUN', 9,
      {'GK': 'aguirre-unai', 'LW': 'manhercz-krisztian', 'CF': 'kakaris-konstantinos', 'RW': 'nagy-akos', 'LD': 'argyropoulos-stylianos', 'CB': 'skoumpakis-dimitrios', 'RD': 'mandic-dusan'}, 'LD', RL('HUN', 'Total Player 2019')),
    # 2026-11-20: the first women's ballot; Netherlands women's head coach. He gave 1/2 (right side) and 4/5 (left side) as pairs
    J('doudesis-evangelos', 'Evangelos Doudesis', 'Netherlands head coach', 'NED', 3,
      {'GK': 'khamraeva-diana', 'LW': 'ausmus-emily', 'CF': 'kearns-tilly', 'RW': 'xenaki-eleni', 'LD': 'fattal-rachel', 'CB': 'garda-krisztina', 'RD': 'tiba-panna'}, 'LW', RL('NED', 'Netherlands head coach'), a='w'),
    # 2026-11-21: Italy head coach. No positions written; "Best player" = Jaksic (Total Player). Drivers per the user: Jaksic LD,
    # Sanahuja RD (Jaksic is a driver, never a wing), so Argyropoulos LW
    J('campagna-alessandro', 'Alessandro Campagna', 'Italy head coach', 'ITA', 10,
      {'GK': 'aguirre-unai', 'LW': 'argyropoulos-stylianos', 'CF': 'kakaris-konstantinos', 'RW': 'mandic-dusan', 'LD': 'jaksic-nikola', 'CB': 'skoumpakis-dimitrios', 'RD': 'sanahuja-bernat'}, 'LD', RL('ITA', 'Italy head coach')),
    # 2026-11-21: club coach only (Olympiacos since 2025/26; Barceloneta 2021-25). "Best player" = Vigvari; wings per the user:
    # Vigvari LW, Zalanki RW; the rest in the slots the user set before (Mandic RD, Argyropoulos LD, Munarriz CB)
    J('fatovic-elvis', 'Elvis Fatović', 'Olympiacos head coach', 'CRO', 11,
      {'GK': 'aguirre-unai', 'LW': 'vigvari-vince', 'CF': 'kakaris-konstantinos', 'RW': 'zalanki-gergo', 'LD': 'argyropoulos-stylianos', 'CB': 'munarriz-alberto', 'RD': 'mandic-dusan'}, 'LW', RL(crest='Olympiacos.png', club='Olympiacos head coach')),
    # 2026-11-21: votes as Hungary captain (also a player in this award). Left/Right from the attacker's view; wings per the user:
    # Vigvari LW, Nagy RW; "MVP" = Argyropoulos
    J('manhercz-krisztian', 'Krisztián Manhercz', 'Hungary captain', 'HUN', 18,
      {'GK': 'aguirre-unai', 'LW': 'vigvari-vince', 'CF': 'kakaris-konstantinos', 'RW': 'nagy-akos', 'LD': 'argyropoulos-stylianos', 'CB': 'skoumpakis-dimitrios', 'RD': 'mandic-dusan'}, 'LD', RL('HUN', 'Hungary captain')),   # 2026-11-29: juror corrected RD Munárriz -> Mandić
    # 2026-11-21: votes as captain of Greece and Olympiacos (also a player in this award); positions as written, CD = CB; MVP Kakaris
    J('genidounias-konstantinos', 'Konstantinos Genidounias', 'Greece captain', 'GRE', 13,
      {'GK': 'aguirre-unai', 'LW': 'vigvari-vince', 'CF': 'kakaris-konstantinos', 'RW': 'zalanki-gergo', 'LD': 'argyropoulos-stylianos', 'CB': 'skoumpakis-dimitrios', 'RD': 'mandic-dusan'}, 'CF', RL('GRE', 'Greece captain', 'Olympiacos.png', 'Olympiacos captain')),
    # 2026-11-21: China men's head coach; positions as written (CD = CB); "mvp" Mandic. Photo sent by the user 2026-11-23
    J('asic-ivan', 'Ivan Asić', 'China head coach', 'CHN', 14,
      {'GK': 'aguirre-unai', 'LW': 'rasovic-strahinja', 'CF': 'kakaris-konstantinos', 'RW': 'mandic-dusan', 'LD': 'manhercz-krisztian', 'CB': 'argyropoulos-stylianos', 'RD': 'sanahuja-bernat'}, 'RW', RL('CHN', 'China head coach')),
    # 2026-11-21: votes as Croatia captain; positions EXACTLY as written (user: never change juror-supplied positions); "najbolji" Mandic
    J('bijac-marko', 'Marko Bijač', 'Croatia captain', 'CRO', 15,
      {'GK': 'aguirre-unai', 'LW': 'manhercz-krisztian', 'CF': 'kakaris-konstantinos', 'RW': 'mandic-dusan', 'LD': 'munarriz-alberto', 'CB': 'skoumpakis-dimitrios', 'RD': 'sanahuja-bernat'}, 'RW', RL('CRO', 'Croatia captain')),
    # 2026-11-22: women's ballot 2; votes as Hungary captain (Euro 2026 guide marks her (C)); positions exactly as written (CD = CB); "Mvp" Ausmus
    J('keszthelyi-rita', 'Rita Keszthelyi', 'Hungary captain', 'HUN', 16,
      {'GK': 'neszmely-boglarka', 'LW': 'ausmus-emily', 'CF': 'joustra-kitty-lynn', 'RW': 'van-de-kraats-simone', 'LD': 'santa-stefania', 'CB': 'crespi-paula', 'RD': 'andrews-abby'}, 'LW', RL('HUN', 'Hungary captain'), a='w'),
    # 2026-11-22: women's ballot 3; votes as a past winner (Total Player 2025); positions exactly as written; "my pick for the 5 pts" Ausmus
    J('tricha-foteini', 'Foteini Tricha', 'Total Player 2025', 'GRE', 17,
      {'GK': 'stamatopoulou-ioanna', 'LW': 'ausmus-emily', 'CF': 'joustra-kitty-lynn', 'RW': 'andrews-abby', 'LD': 'neushul-ryann', 'CB': 'halligan-bronte', 'RD': 'tiba-panna'}, 'LW', RL('GRE', 'Total Player 2025'), a='w'),
    # 2026-11-23: women's ballot 4; votes as a past winner (Total Player 2023, user). 1/2 = right, 4/5 = left; wings per the user:
    # Roemer RW, Ausmus LW, so Ortiz RD, Tricha LD; "the 5 points are for Ryan" = Neushul (CB, as written)
    J('van-de-kraats-simone', 'Simone van de Kraats', 'Total Player 2023', 'NED', 12,
      {'GK': 'terre-martina', 'LW': 'ausmus-emily', 'CF': 'joustra-kitty-lynn', 'RW': 'roemer-jewel', 'LD': 'tricha-foteini', 'CB': 'neushul-ryann', 'RD': 'ortiz-bea'}, 'CB', RL('NED', 'Total Player 2023'), a='w'),
    # 2026-11-24: men's ballot 15; club coach ONLY (user: "only put Uros as Radnicki head coach"; he left the Serbia job in May 2026).
    # His pairs ARE the formation (user, 2026-11-24): Kakaris + Jaksic = CF + CB, Argyropoulos + Rasovic = left (Rasovic LW),
    # Mandic + Dedovic = right (Mandic RW); "(MVP)" = Dedovic
    J('stevanovic-uros', 'Uroš Stevanović', 'Radnički Kragujevac head coach', 'SRB', 19,
      {'GK': 'aguirre-unai', 'LW': 'rasovic-strahinja', 'CF': 'kakaris-konstantinos', 'RW': 'mandic-dusan', 'LD': 'argyropoulos-stylianos', 'CB': 'jaksic-nikola', 'RD': 'dedovic-nikola'}, 'RD', RL(crest='RadnickiKragujevac.png', club='Radnički Kragujevac head coach')),
]

# 2026-11-29 batch (user's WhatsApp schedule): Mon 30 Ortiz + Aquafeed24, Tue 1 Benczúr + VLV, Wed 2 van der Sloot.
# Positions exactly as written; Ausmus always left (user 11-29).
jurors += [
    J('ortiz-bea', 'Bea Ortiz', 'Total Player 2024', 'ESP', 20,
      {'GK': 'terre-martina', 'LW': 'ausmus-emily', 'CF': 'camus-paula', 'RW': 'andrews-abby', 'LD': 'ruiz-elena', 'CB': 'fattal-rachel', 'RD': 'keszthelyi-rita'}, 'LW', RL('ESP', 'Total Player 2024'), a='w'),
    J('benczur-marton', 'Márton Benczúr', 'UVSE head coach', 'HUN', 22,
      {'GK': 'terre-martina', 'LW': 'ausmus-emily', 'CF': 'kearns-tilly', 'RW': 'farago-kamilla', 'LD': 'ruiz-elena', 'CB': 'raney-jordan', 'RD': 'hajdu-kata'}, 'LW', RL(crest='UVSE.png', club='UVSE head coach'), a='w'),
    J('van-der-sloot-sabrina', 'Sabrina van der Sloot', 'Netherlands captain', 'NED', 24,
      {'GK': 'terre-martina', 'LW': 'ausmus-emily', 'CF': 'joustra-kitty-lynn', 'RW': 'van-de-kraats-simone', 'LD': 'prokofyeva-ekaterina', 'CB': 'rogge-bente', 'RD': 'ortiz-bea'}, 'LW', RL('NED', 'Netherlands captain'), a='w'),
]
# media outlets: the card holds the ballot(s) they voted (Aquafeed24 both awards, VLV men only)
AQ_W = {'GK': 'stamatopoulou-ioanna', 'LW': 'ausmus-emily', 'CF': 'kearns-tilly', 'RW': 'andrews-abby', 'LD': 'ortiz-bea', 'CB': 'crespi-paula', 'RD': 'xenaki-eleni'}
AQ_M = {'GK': 'aguirre-unai', 'LW': 'granados-alvaro', 'CF': 'kakaris-konstantinos', 'RW': 'mandic-dusan', 'LD': 'argyropoulos-stylianos', 'CB': 'skoumpakis-dimitrios', 'RD': 'vigvari-vince'}
aq = J('aquafeed', 'Aquafeed24 com', 'Media', '', 21, AQ_W, 'CF', [['text', '', 'aquafeed24.com']])
aq.update({'n': 'aquafeed24.com', 'f': 'aquafeed24.com', 'l': '', 'type': 'Media', 'a': 'w', 'ballots': [{'a': 'w', 'picks': AQ_W, 'tp': 'CF'}, {'a': 'm', 'picks': AQ_M, 'tp': 'LD'}]})
VLV_M = {'GK': 'aguirre-unai', 'LW': 'vigvari-vince', 'CF': 'kakaris-konstantinos', 'RW': 'mandic-dusan', 'LD': 'manhercz-krisztian', 'CB': 'munarriz-alberto', 'RD': 'argyropoulos-stylianos'}
vlv = J('vlv', 'VLV hu', 'Media', '', 23, VLV_M, 'LD', [['text', '', 'vlv.hu']])
vlv.update({'n': 'vlv.hu', 'f': 'vlv.hu', 'l': '', 'type': 'Media', 'a': 'm'})
jurors += [aq, vlv]
DANCE_M = {'GK': 'aguirre-unai', 'LW': 'jaksic-nikola', 'CF': 'kakaris-konstantinos', 'RW': 'mandic-dusan', 'LD': 'argyropoulos-stylianos', 'CB': 'skoumpakis-dimitrios', 'RD': 'munarriz-alberto'}
dh = J('dance-hr', 'Dance hr', 'Media', '', 25, DANCE_M, 'RD', [['text', '', 'dance.hr']])   # Dubrovnik (Danče); men only; TP Munárriz named by the user 11-29
dh.update({'n': 'dance.hr', 'f': 'dance.hr', 'l': '', 'type': 'Media', 'a': 'm'})
jurors += [dh]

# 2026-12-01 batch from the colleague's sheet (GLASOVI M/Z): positions exactly as entered there
jurors += [
    J('varga-zsolt', 'Zsolt Varga', 'Hungary head coach', 'HUN', 26,
      {'GK': 'vogel-soma', 'LW': 'granados-alvaro', 'CF': 'kakaris-konstantinos', 'RW': 'mandic-dusan', 'LD': 'manhercz-krisztian', 'CB': 'skoumpakis-dimitrios', 'RD': 'zalanki-gergo'}, 'LD', RL('HUN', 'Hungary head coach')),
    J('pavlidis-theocharis', 'Theocharis Pavlidis', 'Greece head coach', 'GRE', 48,
      {'GK': 'terre-martina', 'LW': 'ausmus-emily', 'CF': 'kearns-tilly', 'RW': 'makarova-maria', 'LD': 'neushul-ryann', 'CB': 'crespi-paula', 'RD': 'roemer-jewel'}, 'LW', RL('GRE', 'Greece head coach'), a='w'),
    J('martin-david', 'David Martín', 'Spain head coach', 'ESP', 27,
      {'GK': 'aguirre-unai', 'LW': 'martinovic-vasilije', 'CF': 'tahull-roger', 'RW': 'mandic-dusan', 'LD': 'jaksic-nikola', 'CB': 'skoumpakis-dimitrios', 'RD': 'argyropoulos-stylianos'}, 'RW', RL('ESP', 'Spain head coach')),
    J('zalanki-gergo', 'Gergő Zalánki', 'Total Player 2023', 'HUN', 28,
      {'GK': 'aguirre-unai', 'LW': 'argyropoulos-stylianos', 'CF': 'kakaris-konstantinos', 'RW': 'mandic-dusan', 'LD': 'munarriz-alberto', 'CB': 'skoumpakis-dimitrios', 'RD': 'sanahuja-bernat'}, 'LW', RL('HUN', 'Total Player 2023')),
    J('rippon-rebecca', 'Rebecca Rippon', 'Australia head coach', 'AUS', 49,
      {'GK': 'longan-amanda', 'LW': 'ausmus-emily', 'CF': 'joustra-kitty-lynn', 'RW': 'van-de-kraats-simone', 'LD': 'neushul-ryann', 'CB': 'crespi-paula', 'RD': 'garda-krisztina'}, 'LD', RL('AUS', 'Australia head coach'), a='w'),
    J('mandic-dusan', 'Dušan Mandić', 'Total Player 2021 and 2024', 'SRB', 29,
      {'GK': 'vogel-soma', 'LW': 'rasovic-strahinja', 'CF': 'kakaris-konstantinos', 'RW': 'nagy-akos', 'LD': 'argyropoulos-stylianos', 'CB': 'jaksic-nikola', 'RD': 'rasovic-viktor'}, 'LD', RL('SRB', 'Total Player 2021 and 2024')),
    J('del-lungo-marco', 'Marco Del Lungo', 'Italy captain', 'ITA', 30,
      {'GK': 'aguirre-unai', 'LW': 'manhercz-krisztian', 'CF': 'kakaris-konstantinos', 'RW': 'mandic-dusan', 'LD': 'argyropoulos-stylianos', 'CB': 'iocchi-gratta-matteo', 'RD': 'genidounias-konstantinos'}, 'CF', RL('ITA', 'Italy captain')),
    J('jaksic-nikola', 'Nikola Jakšić', 'Serbia captain', 'SRB', 31,
      {'GK': 'aguirre-unai', 'LW': 'rasovic-strahinja', 'CF': 'kakaris-konstantinos', 'RW': 'nagy-akos', 'LD': 'munarriz-alberto', 'CB': 'skoumpakis-dimitrios', 'RD': 'mandic-dusan'}, 'LD', RL('SRB', 'Serbia captain')),
]


# 2026-12-10: votes 32-39 (posted 4-9 Dec) were missing from the site; ballots exactly as in the juror posts (igbuild outbox/jurors.json)
jurors += [
    J('palma-david', 'David Palma', 'Sabadell head coach', 'ESP', 32,
      {'GK': 'terre-martina', 'CF': 'camus-paula', 'CB': 'crespi-paula', 'LW': 'van-de-kraats-simone', 'LD': 'ortiz-bea', 'RW': 'ausmus-emily', 'RD': 'neushul-ryann'}, 'LW', RL(crest='Sabadell.png', club='Sabadell head coach'), a='w'),
    J('bovo-alessandro', 'Alessandro Bovo', 'Brescia head coach', 'ITA', 33,
      {'GK': 'glusac-milan', 'CF': 'tahull-roger', 'CB': 'jaksic-nikola', 'LW': 'vigvari-vince', 'LD': 'vernoux-thomas', 'RW': 'mandic-dusan', 'RD': 'munarriz-alberto'}, 'RW', RL(crest='Brescia.png', club='Brescia head coach')),
    J('ballart-dani', 'Dani Ballart', 'Mataró head coach', 'ESP', 34,
      {'GK': 'terre-martina', 'CF': 'kearns-tilly', 'CB': 'siouti-christina', 'LW': 'ausmus-emily', 'LD': 'fattal-rachel', 'RW': 'andrews-abby', 'RD': 'ortiz-bea'}, 'LW', RL(crest='Mataro.svg', club='Mataró head coach'), a='w'),
    J('di-fulvio-francesco', 'Francesco Di Fulvio', 'Total Player 2022', 'ITA', 35,
      {'GK': 'aguirre-unai', 'CF': 'tahull-roger', 'CB': 'jaksic-nikola', 'LW': 'biel-unai', 'LD': 'argyropoulos-stylianos', 'RW': 'mandic-dusan', 'RD': 'velotto-alessandro'}, 'CF', RL('ITA', 'Total Player 2022')),
    J('munarriz-alberto', 'Alberto Munárriz', 'Spain captain', 'ESP', 37,
      {'GK': 'aguirre-unai', 'CF': 'tahull-roger', 'CB': 'jaksic-nikola', 'LW': 'biel-unai', 'LD': 'manhercz-krisztian', 'RW': 'mandic-dusan', 'RD': 'argyropoulos-stylianos'}, 'CB', RL('ESP', 'Spain captain')),
    J('nyeki-balazs', 'Balázs Nyéki', 'Ferencváros head coach', 'HUN', 38,
      {'GK': 'vogel-soma', 'CF': 'kakaris-konstantinos', 'CB': 'jaksic-nikola', 'LW': 'manhercz-krisztian', 'LD': 'argyropoulos-stylianos', 'RW': 'mandic-dusan', 'RD': 'sanahuja-bernat'}, 'RW', RL(crest='Ferencvaros.svg', club='Ferencváros head coach')),
    J('capanna-marco', 'Marco Capanna', 'SIS Roma head coach', 'ITA', 39,
      {'GK': 'terre-martina', 'CF': 'joustra-kitty-lynn', 'CB': 'crespi-paula', 'LW': 'tricha-foteini', 'LD': 'ruiz-elena', 'RW': 'andrews-abby', 'RD': 'neushul-ryann'}, 'LW', RL(crest='SISRoma.png', club='SIS Roma head coach'), a='w'),
]
H2O_M = {'GK': 'aguirre-unai', 'CF': 'kakaris-konstantinos', 'CB': 'skoumpakis-dimitrios', 'LW': 'argyropoulos-stylianos', 'LD': 'vernoux-thomas', 'RW': 'mandic-dusan', 'RD': 'sanahuja-bernat'}
H2O_W = {'GK': 'aarts-laura', 'CF': 'myriokefalitaki-maria', 'CB': 'perez-nona', 'LW': 'ortiz-bea', 'LD': 'giustini-sofia', 'RW': 'andrews-abby', 'RD': 'fattal-rachel'}
h2o = J('h2opolo', 'H2Opolo ro', 'Media', '', 36, H2O_M, 'RW', [['text', '', 'h2opolo.ro']])
h2o.update({'n': 'H2Opolo', 'f': 'H2Opolo', 'l': '', 'type': 'Media', 'a': 'm', 'ballots': [{'a': 'm', 'picks': H2O_M, 'tp': 'RW'}, {'a': 'w', 'picks': H2O_W, 'tp': 'LW'}]})
jurors += [h2o]
# 2026-12-11: votes 40-42 (posted 10-11 Dec) were missing from the site
VV_M = {'GK': 'glusac-milan', 'CF': 'jaksic-nikola', 'CB': 'munarriz-alberto', 'LW': 'martinovic-vasilije', 'LD': 'fekete-gergo', 'RW': 'mandic-dusan', 'RD': 'sanahuja-bernat'}
vv = J('vaterpolovesti', 'Vaterpolo Vesti', 'Media', '', 40, VV_M, 'RW', [['text', '', 'Media juror']])
vv.update({'n': 'Vaterpolo Vesti', 'f': 'Vaterpolo', 'l': 'Vesti', 'type': 'Media', 'a': 'm'})
jurors += [vv,
    J('matajsz-mark', 'Márk Matajsz', 'Ferencváros head coach', 'HUN', 41,
      {'GK': 'neszmely-boglarka', 'CF': 'joustra-kitty-lynn', 'CB': 'keszthelyi-rita', 'LW': 'plevritou-vasiliki', 'LD': 'ortiz-bea', 'RW': 'andrews-abby', 'RD': 'ausmus-emily'}, 'LD', RL(crest='Ferencvaros.svg', club='Ferencváros head coach'), a='w'),
    J('fernandez-fran', 'Fran Fernández', 'Barceloneta head coach', 'ESP', 42,
      {'GK': 'aguirre-unai', 'CF': 'tahull-roger', 'CB': 'jaksic-nikola', 'LW': 'manhercz-krisztian', 'LD': 'argyropoulos-stylianos', 'RW': 'mandic-dusan', 'RD': 'munarriz-alberto'}, 'CF', RL(crest='Barceloneta.png', club='Barceloneta head coach')),
]
# 2026-12-11: released votes 44-50, added ahead (data.json shows a vote only once live.json has it posted)
jurors += [
    J('macan-marko', 'Marko Macan', 'Waspo 98 Hannover captain', 'CRO', 44,
      {'GK': 'aguirre-unai', 'CF': 'kakaris-konstantinos', 'CB': 'skoumpakis-dimitrios', 'LW': 'argyropoulos-stylianos', 'LD': 'munarriz-alberto', 'RW': 'mandic-dusan', 'RD': 'sanahuja-bernat'}, 'LW', RL(crest='Waspo98Hannover.png', club='Waspo 98 Hannover captain')),
    J('markoch-sergey', 'Sergey Markoch', 'Russia head coach', 'RUS', 45,
      {'GK': 'terre-martina', 'CF': 'joustra-kitty-lynn', 'CB': 'crespi-paula', 'LW': 'ausmus-emily', 'LD': 'markoch-bella', 'RW': 'van-de-kraats-simone', 'RD': 'tricha-foteini'}, 'LW', RL('RUS', 'Russia head coach'), a='w'),
    J('udovicic-dejan', 'Dejan Udovičić', 'USA head coach', 'USA', 47,
      {'GK': 'aguirre-unai', 'CF': 'kakaris-konstantinos', 'CB': 'skoumpakis-dimitrios', 'LW': 'jaksic-nikola', 'LD': 'argyropoulos-stylianos', 'RW': 'mandic-dusan', 'RD': 'sanahuja-bernat'}, 'LD', RL('USA', 'USA head coach')),
    J('granados-alvaro', 'Álvaro Granados', 'Total Player 2025', 'ESP', 51,   # the last juror (user 12-11)
      {'GK': 'aguirre-unai', 'CF': 'tahull-roger', 'CB': 'jaksic-nikola', 'LW': 'martinovic-vasilije', 'LD': 'vigvari-vince', 'RW': 'mandic-dusan', 'RD': 'munarriz-alberto'}, 'CF', RL('ESP', 'Total Player 2025')),
]
# 2026-12-11: the two held women's ballots, so the results count them (they show on the public page once posted)
jurors += [
    J('aznar-javier', 'Javier Aznar', 'Sant Andreu head coach', 'ESP', 43,
      {'GK': 'terre-martina', 'CF': 'joustra-kitty-lynn', 'CB': 'rogge-bente', 'LW': 'ausmus-emily', 'LD': 'yan-siya', 'RW': 'andrews-abby', 'RD': 'ortiz-bea'}, 'GK', RL(crest='SantAndreu.png', club='Sant Andreu head coach'), a='w'),
    J('liosi-kiki', 'Kiki Liosi', 'Vouliagmeni head coach', 'GRE', 46,   # positions not confirmed yet (as in the juror data)
      {'GK': 'terre-martina', 'CF': 'joustra-kitty-lynn', 'CB': 'raney-jordan', 'LW': 'ausmus-emily', 'LD': 'neushul-ryann', 'RW': 'andrews-abby', 'RD': 'xenaki-eleni'}, 'GK', RL(crest='Vouliagmeni.png', club='Vouliagmeni head coach'), a='w'),
]
# 2026-12-11: Total Waterpolo's own media ballot = vote 50, the second-to-last (Granados last)
TW_M = {'GK': 'aguirre-unai', 'CF': 'tahull-roger', 'CB': 'jaksic-nikola', 'LW': 'argyropoulos-stylianos', 'LD': 'vernoux-thomas', 'RW': 'mandic-dusan', 'RD': 'munarriz-alberto'}
TW_W = {'GK': 'terre-martina', 'CF': 'kearns-tilly', 'CB': 'ruiz-elena', 'LW': 'ausmus-emily', 'LD': 'tricha-foteini', 'RW': 'andrews-abby', 'RD': 'fattal-rachel'}
tw = J('totalwaterpolo', 'Total Waterpolo', 'Media', '', 50, TW_M, 'LW', [['text', '', 'Media juror']])
tw.update({'n': 'Total Waterpolo', 'f': 'Total', 'l': 'Waterpolo', 'type': 'Media', 'a': 'm', 'ballots': [{'a': 'm', 'picks': TW_M, 'tp': 'LW'}, {'a': 'w', 'picks': TW_W, 'tp': 'LW'}]})
jurors += [tw]
jurors.sort(key=lambda q: q['order'])   # posting order
# TEST media juror (preview only, user 2026-11-17): a media juror votes in both awards, so the card holds two ballots.
# Not in the sheet and not counted in the standings.
TEST_W = {'GK': 'terre-martina', 'LW': 'ausmus-emily', 'CF': 'leiton-paula', 'RW': 'van-de-kraats-simone', 'LD': 'keszthelyi-rita', 'CB': 'tricha-foteini', 'RD': 'ortiz-bea'}
TEST_M = {'GK': 'glusac-milan', 'LW': 'granados-alvaro', 'CF': 'kakaris-konstantinos', 'RW': 'zalanki-gergo', 'LD': 'vernoux-thomas', 'CB': 'argyropoulos-stylianos', 'RD': 'genidounias-konstantinos'}
tj = J('test-media-juror', 'Test Media Juror', 'Media juror', '', 20, TEST_W, 'CF', [['text', '', 'Media juror · test card, both ballots']])
tj.update({'f': 'Test', 'l': 'Media Juror', 'type': 'Media', 'a': 'w', 'test': True,
           'ballots': [{'a': 'w', 'picks': TEST_W, 'tp': 'CF'}, {'a': 'm', 'picks': TEST_M, 'tp': 'RW'}]})
jurors.append(tj)

# Standings + Total 7 sheets (shown on the Results page only)
# Standings + Total 7s, COMPUTED from every ballot in this file (2026-12-11, results work starts; was a hand-copied
# snapshot of the sheet): 3 points per pick, +5 for the Total Player. The public page only shows them in the results phase.
def _results(js):
    import collections
    pts = {'m': collections.Counter(), 'w': collections.Counter()}; votes = {'m': collections.Counter(), 'w': collections.Counter()}
    tps = {'m': collections.Counter(), 'w': collections.Counter()}; at = {'m': collections.defaultdict(collections.Counter), 'w': collections.defaultdict(collections.Counter)}
    for j in js:
        if j.get('test'): continue
        for bb in j.get('ballots') or [{'a': j['a'], 'picks': j['picks'], 'tp': j['tp']}]:
            a = bb['a']
            for slot, pid in bb['picks'].items():
                bonus = 5 if slot == bb['tp'] else 0
                pts[a][pid] += 3 + bonus; votes[a][pid] += 1; at[a][slot][pid] += 3 + bonus
                if bonus: tps[a][pid] += 1
    st, t7 = {}, {}
    for a in ('m', 'w'):
        order = sorted(pts[a], key=lambda pid: (-pts[a][pid], -tps[a][pid], -votes[a][pid], pid))
        rows, last, rank = [], None, 0
        for i, pid in enumerate(order):
            if pts[a][pid] != last: rank, last = i + 1, pts[a][pid]
            rows.append({'p': pid, 'rank': rank, 'pts': pts[a][pid], 'votes': votes[a][pid], 'tp': tps[a][pid]})
        st[a] = rows
        # Total 7: most points AT the position; a player who tops two positions keeps his best one and the next best
        # at the other moves up (user 12-11: Argyropoulos LD, so Manhercz LW; the left side may still change)
        cand = sorted(((v, slot, pid) for slot in at[a] for pid, v in at[a][slot].items()), reverse=True)
        t, used = {}, set()
        for v, slot, pid in cand:
            if slot in t or pid in used: continue
            t[slot] = pid; used.add(pid)
        t7[a] = t
        # the bench (user 12-11): per position the Total 7 player's points there and the next two best AT that position,
        # players already in the Total 7 left out (a starter is not a sub); same order as the Total 7 (points, then id)
        # pts = the player's TOTAL points (user 12-11: the final placing is decided by hand, so the tally shows everything);
        # 'at' = the points at this position, which only decide who is the next best there
        bench[a] = {slot: {'pts': pts[a][pid], 'at': at[a][slot][pid], 'subs': [{'p': q, 'pts': pts[a][q], 'at': v} for v, q in sorted(((v, q) for q, v in at[a][slot].items() if q not in used), key=lambda x: (-x[0], x[1]))[:2]]}
                    for slot, pid in t.items()}
    return st, t7
bench = {'m': {}, 'w': {}}
standings, total7 = _results(jurors)
# TotalScore24 average rating per standings row, read LIVE from the TotalScore sheet on every build (user 12-11: the
# final standings show each player's rating; never a stale copy). Reversed name order for Chinese names; the juror-fill
# cache only supplies spelling aliases (Mariia Makarova). Missing -> ts None (the page shows a dash) and a warning.
def _ts_live():
    import csv, io, subprocess, unicodedata, urllib.parse
    norm = lambda n: ''.join(c for c in unicodedata.normalize('NFD', n.lower()) if unicodedata.category(c) != 'Mn').replace('-', ' ').strip()
    out = {}
    for tab in ('Svi igrači', 'Žene svi'):
        u = 'https://docs.google.com/spreadsheets/d/1SUoBv5PkgydBCEKREisN1nQXwgjNqF7qBZ7kE0VUAQE/gviz/tq?tqx=out:csv&sheet=' + urllib.parse.quote(tab)
        rows = list(csv.reader(io.StringIO(subprocess.run(['/usr/bin/curl', '-sfL', '--max-time', '30', u], capture_output=True, check=True).stdout.decode('utf-8'))))
        h = rows[0]; i_n, i_a, i_g = h.index('Ime i prezime'), h.index('Avg ocjena'), h.index('Utakmice')
        for r in rows[1:]:
            if r[i_n].strip() and r[i_a].strip(): out[norm(r[i_n])] = (float(r[i_a]), int(float(r[i_g] or 0)))
    return out, norm
try:
    _TS, _norm = _ts_live()
except Exception as ex:
    _TS, _norm = None, None; print('WARNING: TotalScore sheet not readable (%s): standings without ratings' % ex)
_ALIAS = {'Maria Makarova': 'Mariia Makarova'}
for a in standings:
    for r in standings[a]:
        r['ts'] = r['tsg'] = None
        if _TS is None: continue
        n = players[r['p']]['n']; n = _ALIAS.get(n, n)
        hit = _TS.get(_norm(n)) or _TS.get(_norm(' '.join(n.split()[::-1])))
        if hit: r['ts'], r['tsg'] = hit
        elif r['rank'] <= 20: print('WARNING: no TotalScore rating for ' + n)
total7Leader = {a: next((s for s, pid in total7[a].items() if standings[a] and pid == standings[a][0]['p']), None) for a in ('m', 'w')}

# T7 Head-to-Head: the past Total 7s (03_Data/TPAX_Total7_History.csv) and the bracket (draw set 2026-11-16)
# ring photos for the H2H field (tools/prep_t7.py): player name -> {id, photo}
T7P = {v['n']: dict(v, id=k) for k, v in (json.load(open(os.path.join(ROOT, 'site', '_t7p_log.json'))) if os.path.exists(os.path.join(ROOT, 'site', '_t7p_log.json')) else {}).items()}
teams = {}
for r in csv.DictReader(open(HIST, encoding='utf-8')):
    a = 'm' if r['award'] == 'Men' else 'w'
    key = a + '-' + r['year']
    t = teams.setdefault(key, {'a': a, 'year': r['year'], 'label': r['lineup'], 'line': []})
    nm = (r['first_name'] + ' ' + r['last_name']).strip()
    t7log = T7P.get(nm) or {}
    t['line'].append({'pos': r['position'], 'n': nm, 'l': r['last_name'] or nm, 'nat': r['country'], 'tp': r['total_player'].strip().lower() in ('yes', 'y', '1', 'true'),
                      'id': t7log.get('id'), 'ph': bool(t7log.get('photo'))})
G = lambda gid, rnd, label, a=None, b=None, state='draw', **kw: dict({'id': gid, 'round': rnd, 'label': label, 'a': a, 'b': b, 'state': state}, **kw)
# the draw (user, 2026-11-16): men without the 2020 Timeless 7 (it meets the champion in the bonus final), women all 8
DRAW = {'m': [('m-2017', 'm-2021'), ('m-2019', 'm-2024'), ('m-2018', 'm-2023'), ('m-2022', 'm-2025')],
        'w': [('w-2018', 'w-2022'), ('w-2020', 'w-2024'), ('w-2019', 'w-2023'), ('w-2021', 'w-2025')]}
def bracket(a):
    g = [G('%s-qf%d' % (a, i + 1), 'qf', 'QF%d' % (i + 1), x, y, state='next') for i, (x, y) in enumerate(DRAW[a])] + [
G(a + '-sf1', 'sf', 'SF1', state='next'), G(a + '-sf2', 'sf', 'SF2', state='next'), G(a + '-f', 'f', 'Final', state='next')]
    if a == 'm': g.append(G('m-bf', 'bf', 'Bonus final', None, 'm-2020', state='next'))
    return g
h2h = {'m': bracket('m'), 'w': bracket('w')}
# live state (tools/live.json): game dates, live/result state and poll splits, and when each vote was posted on IG
LIVE = json.load(open(os.path.join(ROOT, 'tools', 'live.json'), encoding='utf-8'))
for a in h2h:
    for g in h2h[a]:
        g.update({k: v for k, v in LIVE.get('h2h', {}).get(g['id'], {}).items() if not k.startswith('_')})
# schedule-driven live window: each game is live from its VOTE NOW story (the posting plan, outbox/plan.py) for 24 h
try:
    import importlib.util, datetime as _dt
    _sp = importlib.util.spec_from_file_location('tpaxplan', os.path.expanduser('~/Developer/tpax-ig/outbox/plan.py')); _pl = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_pl)
    for _p in _pl.POSTS:
        _m = re.match(r'h2h-(men|women)-(qf\d|sf\d|f|bf)-\d{4}v\d{4}$', _p['slug'])
        if not _m: continue
        _id = ('m' if _m.group(1) == 'men' else 'w') + '-' + _m.group(2)
        _t = _dt.datetime.strptime(_p['day'][:10] + _p['time'], '%Y-%m-%d%H%M')
        for _g in h2h[_id[0]]:
            if _g['id'] == _id:
                _g['liveFrom'] = _t.strftime('%Y-%m-%dT%H:%M:00+01:00'); _g['liveTo'] = (_t + _dt.timedelta(hours=24)).strftime('%Y-%m-%dT%H:%M:00+01:00')
except Exception as _e:
    print('schedule windows skipped:', _e)
PROD = '--prod' in sys.argv   # the public page: posted votes only, no test card, no examples, no running totals until results
h2hPool = {'m': [k for k in sorted(teams) if k.startswith('m-') and not k.endswith('2020')], 'w': [k for k in sorted(teams) if k.startswith('w-')]}

editions = [
    [2017, '', '', 'Sandro', 'Sukno', [['9', 'points between Sukno and Prlainović'], ['4', 'Croatians in the first Total 7'], ['5', 'names per vote: a Top 5']]],
    [2018, 'Ekaterina', 'Prokofyeva', 'Felipe', 'Perrone', [['1st', 'women’s Total Player'], ['3', 'points between Perrone and Prlainović'], ['2nd', 'place in a row for Prlainović']]],
    [2019, 'Ashleigh', 'Johnson', 'Dénes', 'Varga', [['1', 'goalkeeper has won, in either award'], ['8', 'points between Varga and Di Fulvio'], ['3', 'Pro Recco players in the men’s Total 7']]],
    [2020, 'Maggie', 'Steffens', 'Tibor', 'Benedek', [['21st', 'century’s best: a career vote'], ['4', 'Americans in the women’s Timeless 7'], ['3', 'Hungarians in the men’s Timeless 7']]],
    [2021, 'Maddie', 'Musselman', 'Dušan', 'Mandić', [['1st & 2nd', 'for the Tokyo champions in both awards'], ['4', 'points between Mandić and Filipović'], ['5', 'Serbs in the men’s Total 7']]],
    [2022, 'Maddie', 'Musselman', 'Francesco', 'Di Fulvio', [['2', 'titles in a row for Musselman'], ['3', 'years from runner-up to winner'], ['2nd', 'runner-up finish for Keszthelyi']]],
    [2023, 'Simone', 'van de Kraats', 'Gergő', 'Zalánki', [['1st', 'Dutch winner'], ['109', 'points clear for Zalánki'], ['2', 'winners, both from the right side']]],
    [2024, 'Bea', 'Ortiz', 'Dušan', 'Mandić', [['2nd', 'title for Mandić'], ['1st & 2nd', 'for Sabadell teammates Ortiz and García'], ['4', 'Spaniards in the women’s Total 7']]],
    [2025, 'Foteini', 'Tricha', 'Álvaro', 'Granados', [['20', 'years old: the youngest winner'], ['4th', 'Total 7 in a row for Granados'], ['4', 'Sabadell players in the women’s Total 7']]],
]
hofImgs = sorted(f[:-4] for f in os.listdir(os.path.join(IMG, 'hof')) if f.endswith('.jpg') and not f.endswith('_large.jpg'))
# the year's Total 7 promo collage (tools/prep_t7c.py: site/img/t7c/<key>.jpg + size and edge colour)
T7C = json.load(open(os.path.join(ROOT, 'site', '_t7c_log.json'))) if os.path.exists(os.path.join(ROOT, 'site', '_t7c_log.json')) else {}
for k in teams:
    c = T7C.get(k); teams[k]['col'] = {'w': c['w'], 'h': c['h'], 'bg': c['bg']} if c and os.path.exists(os.path.join(IMG, 't7c', k + '.jpg')) else None
editions = [{'year': e[0], 'w': (e[1] + ' ' + e[2]).strip(), 'm': e[3] + ' ' + e[4], 'facts': e[5], 't7': [k for k in ('w-%d' % e[0], 'm-%d' % e[0]) if k in teams],
             'wImg': next((h for h in hofImgs if h.startswith('%d_Women' % e[0])), None), 'mImg': next((h for h in hofImgs if h.startswith('%d_Men' % e[0])), None)} for e in editions]
hof = []
for h in hofImgs:
    y, g, s = h.split('_', 2)
    nm = ' '.join(w.capitalize() for w in s.split('-'))
    nm = {'Denes Varga': 'Dénes Varga', 'Dusan Mandic': 'Dušan Mandić', 'Gergo Zalanki': 'Gergő Zalánki', 'Alvaro Granados': 'Álvaro Granados', 'Simone Van De Kraats': 'Simone van de Kraats', 'Francesco Di Fulvio': 'Francesco Di Fulvio'}.get(nm, nm)
    hof.append({'year': int(y), 'a': 'm' if g == 'Men' else 'w', 'n': nm, 'img': h})

LOG = json.load(open(os.path.join(ROOT, 'site', '_assets_log.json'))) if os.path.exists(os.path.join(ROOT, 'site', '_assets_log.json')) else {}
fy = {k: v.get('fy', 40) for k, v in LOG.items() if isinstance(v, dict)}
for pid in players: players[pid]['fy'] = fy.get('players/' + pid, 40)
for j in jurors:
    j['fy'] = fy.get('jurors/' + j['id'], 40)
    j['story'] = os.path.exists(os.path.join(IMG, 'stories', j['id'] + '.jpg'))   # the juror's IG vote story (export)
hofFy = {k.split('/', 1)[1]: v for k, v in fy.items() if k.startswith('hof/')}
for h in hof: h['banner'] = os.path.exists(os.path.join(IMG, 'banners', h['img'] + '.jpg'))   # HoF banner export, when there is one
NOTES = {'sf1': 'QF1 v QF2 winners', 'sf2': 'QF3 v QF4 winners', 'f': 'SF1 v SF2 winners', 'bf': 'Champion v 2020 Timeless 7'}
for a in h2h:
    for g in h2h[a]:
        key = g['id'].split('-', 1)[1]
        if key in NOTES: g['note'] = NOTES[key]
        for st, suf in (('imgFaceoff', 'face-off'), ('imgResult', 'result')):   # the game's story graphics (H2H master exports)
            if os.path.exists(os.path.join(IMG, 'h2h', g['id'] + '_' + suf + '.jpg')): g[st] = 'h2h/' + g['id'] + '_' + suf + '.jpg'
# preview only: the H2H master's own sample (men's bonus final, 2024 v the 2020 Timeless 7) shows how an opened game looks
# preview only: QF1 of each bracket shows the live state in the Vote view and a result in the Results view (sample shares)
h2hSample = {'m': {'id': 'm-qf1', 'pa': 58, 'pb': 42}, 'w': {'id': 'w-qf1', 'pa': 61, 'pb': 39}}
# a sample stops once its game has a real result (2026-11-24: men's QF1 decided 41-59)
h2hSample = {k: v for k, v in h2hSample.items() if [g for g in h2h[k] if g['id'] == v['id']][0].get('state') not in ('result', 'closed')}
# preview only: the results opener's example winners (draft 4, approved look), shown with an Example chip until the real standings exist
# the winners' 2025/26 season, shown when a winner plate is in focus (user 12-11). Every line checked against 2 sources.
achievements = {
    'mandic-dusan': ['European champion · Belgrade 2026', 'Euro final MVP · Euro MVP Team', 'Champions League bronze'],
    'ausmus-emily': ['World Cup champion · Sydney 2026', 'World Cup top scorer · 11 goals', 'NCAA champion · tournament MVP', 'Cutino Award 2026'],
}   # sources: worldaquatics.com + Wikipedia/naslovi.net (Euro), total-waterpolo.com + infostart.hu (CL); worldaquatics.com + usawaterpolo.org (WC), usctrojans.com + swimswam/Swimming World (NCAA, Cutino)
resultsSample = None   # 2026-12-11: the real standings exist now (the Example chip goes)

PHASE = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else 'vote'
# GUARD (user 2026-12-11): the results page goes public only after a double confirmation in chat (user asks, Claude asks
# back, user confirms). A public build in any phase but 'vote' needs the unlock file, created only after that confirmation.
if PROD and PHASE != 'vote' and not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.results_go_live_confirmed')):
    sys.exit('BLOCKED: public build in phase %r needs the double confirmation (tools/.results_go_live_confirmed)' % PHASE)
if PROD:
    posted = LIVE.get('posted', {})
    jurors = [j for j in jurors if not j.get('test') and j['id'] in posted]
    for j in jurors:
        j['posted'] = posted[j['id']].get('at'); j['ig'] = posted[j['id']].get('ig') or j.get('ig')
        j['story'] = j['story']   # the story graphic is pushed with the vote
    h2hSample = resultsSample = None
    if PHASE != 'results':
        standings = {'m': [], 'w': []}; total7 = {'m': {}, 'w': {}}; total7Leader = {'m': None, 'w': None}; bench = {'m': {}, 'w': {}}
    keep = set()
    for j in jurors:
        for b in j.get('ballots') or [{'picks': j['picks']}]: keep.update(b['picks'].values())
    keep.update(r['p'] for a in standings for r in standings[a])
    players = {k: v for k, v in players.items() if k in keep}
import datetime
data = {
    'v': 1, 'ah': fingerprints(), 'updated': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'phase': PHASE, 'preview': not PROD,
    'edition': 'TPA X', 'season': '2025/26', 'resultsDate': '2026-12-22', 'ig': 'https://www.instagram.com/total_waterpolo/', 'igStories': 'https://www.instagram.com/stories/total_waterpolo/',   # a game's own Story link (g.story) wins over the account's Stories
    'players': players, 'jurors': jurors, 'standings': standings, 'achievements': achievements, 'total7': total7, 'total7Leader': total7Leader, 'total7Bench': bench,
    'crestLight': sorted(f for f in os.listdir(os.path.join(IMG, 'crests', 'light')) if not f.startswith('.') and not f.endswith('.webp')) if os.path.isdir(os.path.join(IMG, 'crests', 'light')) else [], 'h2h': h2h, 'h2hSample': h2hSample, 'resultsSample': resultsSample, 'h2hTeams': teams, 'hofFy': hofFy, 'resultsStory': None, 'h2hPool': h2hPool, 'editions': editions, 'hof': hof,
}
os.makedirs(os.path.join(ROOT, 'site', 'data'), exist_ok=True)
out = os.path.join(ROOT, 'site', 'data', 'data.json' if PROD else 'preview.json')   # data.json = public (posted votes only); preview.json = every vote, for the previews
json.dump(data, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('wrote', out, os.path.getsize(out), 'bytes;', len(jurors), 'votes,', len(players), 'players,', len(teams), 'past Total 7s,', len(hof), 'HoF')
