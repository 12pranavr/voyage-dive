# The drawings that the rehearsal shows to Claude instead of the owner's screen: page.jpg, face.jpg, board.jpg and board2.jpg.
import os
from PIL import Image, ImageDraw, ImageFont
O = os.path.dirname(os.path.abspath(__file__)); f = lambda n: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', n)
im = Image.new('RGB', (1400, 900), (15, 15, 15)); g = ImageDraw.Draw(im); g.rectangle((300, 14, 900, 54), fill=(35, 35, 35)); g.text((320, 22), 'Search', fill=(170, 170, 170), font=f(22))
for i, t in enumerate(['V12 engine explained', 'How to price a biscuit', 'Relaxing rain sounds', 'Dhurandhar title track', 'Camera moves for beginners', 'Goa in 4K']):
    x, y = 200 + (i % 3) * 400, 100 + (i // 3) * 380; g.rectangle((x, y, x + 370, y + 210), fill=(60 + i * 25, 90, 160 - i * 20)); g.text((x, y + 225), t, fill='white', font=f(22))
for i, t in enumerate(('Home', 'Shorts', 'Subscriptions')): g.text((20, 90 + i * 50), t, fill='white', font=f(20))
im.save(O + '/page.jpg', quality=80)
im = Image.new('RGB', (1200, 800), 'white'); g = ImageDraw.Draw(im); g.ellipse((420, 180, 760, 600), fill=(224, 172, 130)); g.rectangle((430, 150, 750, 260), fill=(40, 30, 25)); g.ellipse((500, 320, 540, 350), fill='black'); g.ellipse((640, 320, 680, 350), fill='black'); g.arc((530, 420, 650, 520), 0, 180, fill='red', width=8); g.rectangle((380, 600, 800, 800), fill=(30, 90, 200)); im.save(O + '/face.jpg', quality=85)

# A made-up board, once untidy and once in columns.
NOTES = ['Music: slow piano', 'Location: old bakery', 'Shot: car park at night', 'Music: drum loop', 'Location: beach road', 'Shot: close-up of hands', 'Music: temple bells', 'Shot: drone over the city']
def board(file, places, heads=()):
    im = Image.new('RGB', (1400, 900), (236, 236, 240)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1400, 46), fill=(255, 255, 255)); d.text((90, 12), 'Film board', fill=(30, 30, 30), font=f(20))
    d.rectangle((0, 46, 78, 900), fill=(255, 255, 255))
    for k, t in enumerate(['Note', 'Link', 'To-do', 'Line', 'Board', 'Column', 'Comment', 'Upload']): y = 80 + k * 84; d.rounded_rectangle((19, y, 59, y + 40), 8, outline=(120, 120, 130), width=2); d.text((14, y + 46), t, fill=(70, 70, 80), font=f(14))
    for t, x in heads: d.rounded_rectangle((x, 90, x + 330, 800), 10, fill=(222, 224, 232)); d.text((x + 16, 102), t, fill=(20, 20, 20), font=f(22))
    for t, (x, y) in zip(NOTES, places): d.rounded_rectangle((x, y, x + 270, y + 74), 8, fill=(255, 255, 255), outline=(205, 205, 212)); d.text((x + 14, y + 25), t, fill=(25, 25, 25), font=f(18))
    im.save(O + '/' + file, quality=80)
board('board.jpg', [(860, 130), (180, 560), (520, 300), (200, 140), (980, 640), (900, 390), (560, 700), (170, 350)])
board('board2.jpg', [(140, 150), (510, 150), (880, 150), (140, 240), (510, 240), (880, 240), (140, 330), (880, 330)], [('Music', 110), ('Locations', 480), ('Shots', 850)])

# A mail inbox, one open mail, the edit page and the colour page of a film editor, and a page with one video.
MAILS = [('Rahul Menon', 'Bangalore shoot, new dates', 'Can we move it to the 6th? We would need you for five days', '9:02 AM'), ('Star Sound Studio', 'Your mix is ready', 'Hi team, the final mix of the promo is up for download', '8:41 AM'), ('Priya N', 'Ice bath party on Sunday', 'Hey! Are you joining us this Sunday at five? Bring a towel', '8:15 AM'),
    ('Payments', 'Receipt for your December plan', 'Thank you, we received your payment', 'Dec 24'), ('Kavya (client)', 'Feedback on cut 3', 'We love it. Two small notes: the logo is too big, and hold the last shot longer', 'Dec 24'), ('Lens Weekly', '12 new lenses for 2027', 'This week: anamorphic on a budget', 'Dec 23')]
im = Image.new('RGB', (1400, 900), 'white'); g = ImageDraw.Draw(im); g.rectangle((0, 0, 220, 900), fill=(243, 246, 251)); g.rounded_rectangle((16, 70, 150, 118), 14, fill=(194, 231, 255)); g.text((44, 84), 'Compose', fill=(0, 29, 53), font=f(18)); g.text((40, 140), 'Inbox   6', fill=(20, 20, 20), font=f(17)); g.rounded_rectangle((240, 14, 900, 56), 20, fill=(233, 238, 246)); g.text((270, 25), 'Search mail', fill=(90, 90, 90), font=f(18))
for i, (a, b, c, t) in enumerate(MAILS): y = 90 + i * 48; g.line((230, y + 47, 1390, y + 47), fill=(230, 232, 235)); g.text((250, y + 14), a, fill=(20, 20, 20), font=f(17)); g.text((470, y + 14), b + '  -  ' + c, fill=(60, 60, 60), font=f(16)); g.text((1310, y + 14), t, fill=(60, 60, 60), font=f(15))
im.save(O + '/mail.jpg', quality=80)
im = Image.new('RGB', (1400, 900), 'white'); g = ImageDraw.Draw(im); g.rectangle((0, 0, 220, 900), fill=(243, 246, 251)); g.text((250, 80), 'Bangalore shoot, new dates', fill=(20, 20, 20), font=f(28)); g.text((250, 140), 'Rahul Menon   to me', fill=(40, 40, 40), font=f(17))
for i, t in enumerate(['Hi!', '', 'The location is free again. Can we move the Bangalore shoot to the 6th?', 'We would need you there for five days, the fee stays as agreed.', 'Let me know soon, I have to book the crew.', '', 'Rahul']): g.text((250, 200 + i * 28), t, fill=(30, 30, 30), font=f(18))
g.rounded_rectangle((250, 450, 350, 490), 18, outline=(120, 120, 120)); g.text((275, 460), 'Reply', fill=(40, 40, 40), font=f(17)); im.save(O + '/thread.jpg', quality=80)
WORDS = {}
def editor(file, inspector, bottom, page, more=()):
    im = Image.new('RGB', (1400, 900), (33, 33, 38)); g = ImageDraw.Draw(im); words = WORDS[file] = []
    def w(x, y, t, size=15, fill=(200, 200, 205)): g.text((x, y), t, fill=fill, font=f(size)); a = g.textbbox((x, y), t, font=f(size)); words.append([t, [a[0], a[1], a[2] - a[0], a[3] - a[1]]])
    for x, t in ((20, 'Media Pool'), (130, 'Effects'), (210, 'Index'), (620, 'Porsche promo'), (1130, 'Mixer'), (1200, 'Metadata'), (1300, 'Inspector')): w(x, 14, t)
    for k, t in enumerate(('doom_shot_01.mov', 'doom_shot_02.mov', 'doom_shot_03.mov', 'music_bed.wav', *more)): x, y = 20 + (k % 2) * 180, 70 + (k // 2) * 140; g.rectangle((x, y, x + 160, y + 90), fill=(70 + 30 * k, 60, 50)); w(x, y + 98, t, 13)
    g.rectangle((400, 60, 1060, 430), fill=(12, 12, 14)); g.polygon([(520, 330), (600, 250), (820, 245), (940, 330)], fill=(150, 25, 25)); w(700, 445, '01:00:06:12', 16)
    for k, t in enumerate(inspector): w(1090, 70 + k * 34, t, 14)
    bottom(g, w)
    for k, t in enumerate(('Media', 'Cut', 'Edit', 'Fusion', 'Color', 'Fairlight', 'Deliver')): w(420 + k * 90, 872, t, 15, (255, 255, 255) if t == page else (130, 130, 135))
    im.save(O + '/' + file, quality=82)
def tracks(g, w):
    for k, t in enumerate(('V2', 'V1', 'A1')): g.rectangle((0, 560 + k * 80, 90, 634 + k * 80), fill=(45, 45, 50)); w(16, 585 + k * 80, t, 16)
    for x, x2, t, c in ((100, 420, 'doom_shot_01.mov', (60, 90, 130)), (424, 900, 'doom_shot_02.mov', (150, 90, 60)), (904, 1290, 'doom_shot_03.mov', (60, 90, 130))): g.rectangle((x, 642, x2, 712), fill=c); w(x + 10, 650, t, 13)
    g.rectangle((100, 722, 1290, 790), fill=(50, 110, 70)); w(110, 730, 'music_bed.wav', 13)
    for k, t in enumerate(('01:00:00:00', '01:00:04:00', '01:00:08:00', '01:00:12:00')): w(110 + k * 300, 520, t, 12)
    g.rectangle((424, 642, 900, 712), outline=(230, 90, 60), width=3); g.line((640, 515, 640, 800), fill=(230, 60, 50), width=2)
def wheels(g, w, temp='0.0'):
    for k, t in enumerate(('Lift', 'Gamma', 'Gain', 'Offset')): g.ellipse((60 + k * 220, 590, 200 + k * 220, 730), outline=(150, 150, 155), width=3); w(110 + k * 220, 560, t); w(80 + k * 220, 745, '0.00  0.00  0.00' if t in ('Lift', 'Gamma') else '1.00  1.00  1.00' if t == 'Gain' else '25.00  25.00  25.00', 12)
    for k, t in enumerate(('Temp', temp, 'Tint', '0.00', 'Contrast', '1.000', 'Pivot', '0.435', 'Mid/Detail', '0.00')): w(60 + k * 85, 520, t, 14)
    for k, t in enumerate(('Color Boost', '0.00', 'Shadows', '0.00', 'Highlights', '0.00', 'Saturation', '50.00', 'Hue', '50.00')): w(60 + k * 85, 800, t, 14)
editor('resolve.jpg', ['doom_shot_02.mov', 'Transform', 'Zoom      X 1.000   Y 1.000', 'Position  X 0.000   Y 0.000', 'Rotation Angle   0.000', 'Cropping', 'Dynamic Zoom', 'Composite', 'Speed Change'], tracks, 'Edit')
editor('footage.jpg', ['doom_shot_02.mov', 'Transform', 'Zoom      X 1.000   Y 1.000', 'Position  X 0.000   Y 0.000', 'Rotation Angle   0.000', 'Cropping', 'Dynamic Zoom', 'Composite', 'Speed Change'], tracks, 'Edit', ('Moonsday_Porsche_footage', 'porsche_take_1.mov'))
editor('warm.jpg', ['Clip', 'Node 01'], lambda g, w: wheels(g, w, '620.0'), 'Color')
editor('color.jpg', ['Clip', 'Node 01'], wheels, 'Color')
import json; json.dump(WORDS, open(O + '/words.json', 'w'))
im = Image.new('RGB', (1400, 900), (15, 15, 15)); g = ImageDraw.Draw(im); g.rectangle((60, 80, 960, 586), fill=(40, 60, 90)); g.ellipse((420, 200, 600, 420), fill=(224, 172, 130)); g.rectangle((60, 580, 400, 586), fill=(255, 0, 0)); g.text((60, 610), 'Three point lighting for interviews', fill='white', font=f(26)); g.text((60, 655), 'Light School   412K subscribers', fill=(170, 170, 170), font=f(18))
for k in range(4): g.rectangle((1000, 80 + k * 130, 1180, 185 + k * 130), fill=(60 + 40 * k, 80, 120)); g.text((1190, 90 + k * 130), ('Cheap key lights', 'Soft or hard?', 'Rembrandt light', 'Night interiors')[k], fill='white', font=f(17))
im.save(O + '/watch.jpg', quality=82)
