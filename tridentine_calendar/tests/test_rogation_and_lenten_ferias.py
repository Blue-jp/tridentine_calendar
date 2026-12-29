import datetime as dt
import unittest

import icalendar as ical

from .. import movable_feasts as mf
from ..tridentine_calendar import LiturgicalCalendar


class TestMajorRogation(unittest.TestCase):
    def test_easter_tuesday_transfer(self):
        self.assertEqual(mf.MajorRogation.date(2038), dt.date(2038, 4, 27))
        self.assertEqual(mf.MajorRogation.date(2011), dt.date(2011, 4, 26))
        self.assertEqual(mf.MajorRogation.date(2025), dt.date(2025, 4, 25))

    def test_rogation_mass_does_not_displace_cantate_or_mark(self):
        date = dt.date(2027, 4, 25)
        for lang, name, mass, commemoration, bad_label in (
            ('ja', ' 大祈願祭', '二級の随意ミサ', '特権的記念', '二級の祝日'),
            ('en', 'Major Rogation', 'Class II votive Mass',
             'privileged commemoration', 'Class II feast'),
            ('fr', 'La Grande Litanie', 'messe votive de IIe classe',
             'mémoire des Litanies majeures est privilégiée', 'fête de'),
        ):
            cal = LiturgicalCalendar(2027, lang=lang)
            self.assertEqual([(e.name, e.color) for e in cal[date]], [
                (mf.CantateSunday.name, 'White'), ('St. Mark', 'Red'),
                (mf.MajorRogation.name, 'Violet')])
            for html in (False, True):
                with self.subTest(lang=lang, html=html):
                    out = ical.Calendar.from_ical(cal.to_ical(html_formatting=html))
                    events = [e for e in out.walk('VEVENT') if e['dtstart'].dt == date]
                    self.assertEqual(len(events), 3)
                    self.assertTrue(str(events[1]['SUMMARY']).startswith('› '))
                    self.assertEqual(str(events[2]['SUMMARY']), name)
                    desc = str(events[2]['DESCRIPTION'])
                    self.assertIn(mass, desc)
                    self.assertIn(commemoration, desc)
                    self.assertNotIn(bad_label, desc)
                    self.assertIn('https://en.wikipedia.org/wiki/Rogation_days', desc)


class TestFebruaryFeriaCommemorations(unittest.TestCase):
    def test_weekday_is_commemorated_at_the_apostles_mass(self):
        cases = (
            (2024, 22, 'Thursday in the first week of Lent',
             'jeudi de la première semaine de Carême'),
            (2026, 24, 'Tuesday in the first week of Lent',
             'mardi de la première semaine de Carême'),
            (2027, 22, 'Monday in the second week of Lent',
             'lundi de la deuxième semaine de Carême'),
            (2027, 24, 'Wednesday in the second week of Lent',
             'mercredi de la deuxième semaine de Carême'),
            (2029, 22, 'Thursday in the first week of Lent',
             'jeudi de la première semaine de Carême'),
            (2032, 25, 'Wednesday in the second week of Lent',
             'mercredi de la deuxième semaine de Carême'),
            (2034, 24, 'Friday after Ash Wednesday',
             'vendredi après le mercredi des Cendres'),
        )
        for lang in ('en', 'fr'):
            cal = LiturgicalCalendar(sorted({row[0] for row in cases}), lang=lang)
            for year, day, english, french in cases:
                date = dt.date(year, 2, day)
                with self.subTest(lang=lang, date=date):
                    feast = cal[date][0]
                    self.assertEqual(feast.rank, 2)
                    self.assertEqual(feast.name, 'Chair of St. Peter' if day == 22
                                     else mf.StMatthias.name)
                    body = feast.generate_description().split('\n\n')[0]
                    if lang == 'en':
                        clause = f'{english} is commemorated at this Mass.'
                        self.assertNotIn('only as a commemoration', body)
                    else:
                        clause = f'À cette messe, on fait mémoire du {french}.'
                        self.assertNotIn('seulement comme une commémoraison', body)
                    self.assertTrue(body.endswith(clause), body)
                    if day == 22:
                        self.assertLess(body.index('Paul'), body.index(clause))
                    else:
                        self.assertNotIn('Paul', body)
