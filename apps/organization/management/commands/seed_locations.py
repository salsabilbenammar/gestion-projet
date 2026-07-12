from django.core.management.base import BaseCommand

from apps.organization.models import Continent, Country, WorkLocation

# (company_name, city)
LOCATIONS_DATA = {
    'Europe': {
        'Allemagne': [
            ('LEONI AG (siège du Groupe)', 'Nuremberg'),
            ('LEONI Bordnetz-Systeme GmbH', 'Kitzingen'),
            ('LEONI Kabelsysteme GmbH', 'Neu-Ulm'),
            ('LEONI Bordnetz-Systeme GmbH', 'Wolfsburg'),
            ('LEONI Bordnetz-Systeme GmbH', 'Munich'),
            ('LEONI Bordnetz-Systeme GmbH', 'Neuburg an der Donau'),
            ('LEONI Bordnetz-Systeme GmbH', 'Meerane'),
            ('LEONI Bordnetz-Systeme GmbH', 'Ginsheim-Gustavsburg'),
            ('LEONI Bordnetz-Systeme GmbH', 'Böblingen'),
            ('LEONI Bordnetz-Systeme GmbH', 'Garching'),
            ('LEONI Bordnetz-Systeme GmbH', 'Köln'),
            ('LEONI Bordnetz-Systeme GmbH', 'Weissach'),
            ('LEONI Bordnetz-Systeme GmbH', 'Dingolfing'),
            ('LEONI Bordnetz-Systeme GmbH', 'Fellbach'),
        ],
        'République tchèque': [
            ('LEONI Wiring Systems Czech, s.r.o.', 'Turnov'),
        ],
        'France': [
            ('LEONI Wiring Systems France S.A.S.', 'Bellegarde'),
            ('LEONI Wiring Systems France S.A.S.', 'Lacanche'),
            ('LEONI Wiring Systems France S.A.S.', 'Montigny-le-Bretonneux'),
        ],
        'Italie': [
            ('LEONI Italy S.p.A.', 'Felizzano (AL)'),
        ],
        'Pologne': [
            ('LEONI Wiring Systems Poland Sp. z o.o.', 'Ostrzeszów'),
        ],
        'Portugal': [
            ('Leonische Portugal Lda.', 'Guimarães'),
        ],
        'Roumanie': [
            ('LEONI Wiring Systems RO S.R.L.', 'Bistrita (site n°14)'),
            ('LEONI Wiring Systems RO S.R.L.', 'Bistrita (site n°24)'),
            ('LEONI Wiring Systems RO S.R.L.', 'Cluj Napoca'),
            ('LEONI Wiring Systems Arad S.R.L.', 'Arad'),
            ('LEONI Wiring Systems Arad S.R.L.', 'Beius (n°47A)'),
            ('LEONI Wiring Systems Arad S.R.L.', 'Beius (n°20)'),
            ('LEONI Wiring Systems ARAD S.R.L.', 'Marghita'),
            ('LEONI Wiring Systems Pitesti S.R.L.', 'Bascov'),
            ('LEONI Wiring Systems Pitesti S.R.L.', 'Bumbești Jiu'),
        ],
        'Serbie': [
            ('LEONI Wiring Systems Southeast d.o.o. Prokuplje', 'Prokuplje (unité BMW)'),
            ('LEONI Wiring Systems Southeast d.o.o. Prokuplje', 'Niš (unité BMW)'),
            ('LEONI Wiring Systems Southeast d.o.o. Prokuplje', 'Kraljevo (unité MB)'),
        ],
        'Slovaquie': [
            ('LEONI Wiring Systems Slovakia', 'Trenčín (Soblahovská)'),
            ('LEONI Wiring Systems Slovakia', 'Dubnica nad Váhom (Priemyselná)'),
            ('LEONI Wiring Systems Slovakia', 'Dubnica nad Váhom (bâtiment ORION)'),
            ('LEONI Wiring Systems Slovakia', 'Trenčín (Bratislavská)'),
        ],
        'Espagne': [
            ('LEONI Wiring Systems Spain, S.L.U.', 'Cornellà de Llobregat (Barcelone)'),
        ],
        'Ukraine': [
            ('LEONI Wiring Systems UA GmbH', 'Kolomyia'),
            ('LEONI Wiring Systems UA GmbH', 'Nezhukhiv (district de Stryi)'),
        ],
        'Royaume-Uni': [
            ('LEONI Wiring Systems U.K. Ltd.', 'Newcastle-under-Lyme, Staffordshire'),
        ],
    },
    'Asie': {
        'Chine': [
            ('LEONI Electrical Systems (Jining) Co., Ltd.', 'Jining'),
            ('LEONI Electrical Systems (Penglai) Co., Ltd.', 'Penglai, Yantai (Shandong)'),
            ('Langfang LEONI Wiring Systems Co., Ltd.', 'Langfang'),
            ('LEONI Wiring Systems (Tieling) Co., Ltd.', 'Tieling (Liaoning)'),
            ('LEONI Electrical Systems (Shanghai) Co., Ltd.', 'Shanghai'),
            ('LEONI Electrical Systems (Changzhou) Co., Ltd.', 'Changzhou'),
        ],
        'Inde': [
            ('LEONI Wiring Systems (Pune) Private Limited', 'Pirangut, Pune'),
        ],
        'Corée du Sud': [
            ('LEONI Wiring Systems Korea Inc.', 'Busan'),
        ],
    },
    'Amérique du Nord': {
        'Mexique': [
            ('LEONI Wiring Systems de Durango S.A. de C.V.', 'Durango'),
            ('LEONI Wiring Systems Mexicana S.A. de C.V.', 'Hermosillo (site 1)'),
            ('LEONI Wiring Systems Mexicana S.A. de C.V.', 'Hermosillo (site 2)'),
            ('LEONI Wiring Systems de Yucatán S.A. de C.V.', 'Mérida (site 1, Pacabtún)'),
            ('LEONI Wiring Systems de Yucatán S.A. de C.V.', 'Mérida (site 2, El Roble II)'),
            (
                'LEONI Wiring Systems Services de Hermosillo S.A. de C.V.',
                'Hermosillo (Shared Service Center Amérique)',
            ),
        ],
        'États-Unis': [
            ('LEONI Wiring Systems Inc.', 'Troy, Michigan'),
        ],
    },
    'Amérique du Sud': {
        'Paraguay': [
            ('LEONI Wiring Systems de Paraguay S.R.L.', 'San Lorenzo (près d\'Asunción)'),
        ],
    },
    'Afrique du Nord': {
        'Égypte': [
            ('LEONI Wiring Systems Egypt S.A.E.', 'Sahel Asyut'),
            ('LEONI Wiring Systems Egypt S.A.E.', 'Badr City (Badr 4)'),
            ('LEONI Wiring Systems Egypt S.A.E.', 'Nasr City, Le Caire'),
        ],
        'Maroc': [
            ('LEONI Wiring Systems Aïn Sebaâ', 'Aïn Sebaâ, Casablanca'),
            ('LEONI Wiring Systems Bouskoura', 'Bouskoura'),
            ('LEONI Wiring Systems Bouznika', 'Bouznika'),
            ('LEONI Wiring Systems Berrechid', 'Berrechid'),
            ('LEONI Wiring Systems Agadir', 'Drarga, Agadir'),
        ],
        'Tunisie': [
            (
                'LEONI Wiring Systems Tunisia SARL',
                'Monastir (Zone Industrielle Menzel Hayet-Ras Marj)',
            ),
            (
                'LEONI Wiring Systems Tunisia SARL',
                'Mateur (Nord) (Zone Industrielle de Mateur, Route de Bizerte)',
            ),
            (
                'LEONI Wiring Systems Tunisia SARL',
                'Mateur (Sud) (Zone Industrielle de Mateur, Route de Bizerte)',
            ),
            (
                'LEONI Wiring Systems Tunisia SARL',
                'Sousse (Messaadine) — Zone Industrielle Messaadine, Route de M\'Saken',
            ),
            (
                'LEONI Wiring Systems Tunisia SARL',
                'Sousse Nord (Kalâa Kebira) — Route de Sidi Bouali, Zone Industrielle',
            ),
            (
                'LEONI Wiring Systems Tunisia SARL',
                'Sousse (LTN3) — Boulevard Dr Taieb Hachicha',
            ),
        ],
    },
}


class Command(BaseCommand):
    help = 'Charge continents, pays et sites LEONI (lieux de travail).'

    def handle(self, *args, **options):
        created_continents = 0
        created_countries = 0
        created_sites = 0

        for continent_name, countries in LOCATIONS_DATA.items():
            continent, c_created = Continent.objects.get_or_create(name=continent_name)
            if c_created:
                created_continents += 1

            for country_name, sites in countries.items():
                country, country_created = Country.objects.get_or_create(
                    continent=continent,
                    name=country_name,
                )
                if country_created:
                    created_countries += 1

                for company_name, city in sites:
                    _, site_created = WorkLocation.objects.get_or_create(
                        country=country,
                        company_name=company_name,
                        city=city,
                    )
                    if site_created:
                        created_sites += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Terminé : {created_continents} continent(s), '
                f'{created_countries} pays, {created_sites} site(s). '
                f'Total DB = {Continent.objects.count()} continents, '
                f'{Country.objects.count()} pays, '
                f'{WorkLocation.objects.count()} sites.'
            )
        )
