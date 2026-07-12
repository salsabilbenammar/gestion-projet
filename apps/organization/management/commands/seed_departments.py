from django.core.management.base import BaseCommand

from apps.organization.models import Department, Poste

DEPARTMENTS_DATA = {
    'Qualité': [
        'Expert Quality Audit',
        'Lead Specialist/Expert Quality Systems',
        'TL (Team Leader) Quality Laboratory',
        'TL Quality Project',
        'Specialist Sampling Audit',
        'Sampling Auditor',
        'Specialist Quality Documents & Data Administration',
        'Specialist Supplier Quality Assurance',
        'Expert Customer Quality Management',
        'Shift Leader Operations Quality (Product)',
        'Team Leader Operations Quality',
    ],
    'Production & Industrie': [
        'Shift Leader Production',
        'Segment Leader',
        'Specialist Production Engineering',
        'Specialist Industrial Engineering',
        'Specialist Production Technology',
        'Clerk Production Inspector',
        'Clerk Production Trainer',
        'Specialist Operational Excellence Methods & Tools',
        'Expert Production Technology / Engineering',
    ],
    'Maintenance': [
        'Specialist/Lead Specialist/Expert Technician Maintenance',
        'TL Maintenance',
    ],
    'Logistique & Supply Chain': [
        'Specialist Material Flow Planning',
        'Specialist Customer Demand Planning',
        'Shift Leader Warehouse / TL Warehouse',
        'Clerk Storekeeper',
        'TL Procurement Management',
        'Specialist Procurement Management',
        'Expert Master Production Schedule',
        'Lead Specialist Parts Management & VAVE Support',
    ],
    'Ressources humaines': [
        'Specialist HR Business Partner / HR Business Partner',
        'Lead Specialist HR Analytics, Workforce Planning & Reporting',
        'Specialist Labour Relations & HR Compliance',
        'Specialist Training',
        'Specialist/Lead Specialist Travel Management',
        'Organizational Management Administrator',
        'S-E-SE Time & Attendance',
        'S-E-SE Accountant',
    ],
    'IT': [
        'Expert Digital Workplace',
        'Expert IT Process Consulting',
        'IT Network Support – 2nd Level Operations',
        'Lead Specialist IT Operations',
        'RPA Developer – UiPath & Power Automate',
        'SAP BW/4 Senior Consultant',
        'Lead Expert/Expert IT Infrastructure Engineer (SCCM/Intune)',
        'AI Community Enabler – Tech Expert & Change Manager',
    ],
    'Finance': [
        'Expert Financial Controller',
        'Specialist Capacity Planning, CapEx & Fix Assets',
    ],
    'Sécurité, santé & environnement': [
        'Expert HSEE / Lead Specialist HSEE',
        'Nurse Medical Care',
    ],
    'Autres': [],
}


class Command(BaseCommand):
    help = 'Charge les départements et postes de référence dans la base.'

    def handle(self, *args, **options):
        created_deps = 0
        created_postes = 0

        for dep_name, postes in DEPARTMENTS_DATA.items():
            department, dep_created = Department.objects.get_or_create(name=dep_name)
            if dep_created:
                created_deps += 1

            for poste_name in postes:
                _, poste_created = Poste.objects.get_or_create(
                    department=department,
                    name=poste_name,
                )
                if poste_created:
                    created_postes += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Terminé : {created_deps} département(s) créé(s), '
                f'{created_postes} poste(s) créé(s). '
                f'Total DB = {Department.objects.count()} départements, '
                f'{Poste.objects.count()} postes.'
            )
        )
