#!/usr/bin/env python
import os
import django
import random
import time
from datetime import date, timedelta, datetime, time as dtime
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cabinet_radiologie.settings')
django.setup()

from core.models import (
    User, Patient, Radiologue, Manipulateur, Equipement, 
    Examen, TypeTraitement, RendezVous, Facture, Paiement,
    Presence, CompteRendu, Interpretation, ProtocoleExamen
)

def clear_all_data():
    """Vider toutes les tables dans l'ordre pour éviter les conflits de clés étrangères"""
    print("\nNettoyage de la base de données...")
    
    # Ordre de suppression (dépendances d'abord)
    Interpretation.objects.all().delete()
    Paiement.objects.all().delete()
    Facture.objects.all().delete()
    RendezVous.objects.all().delete()
    Presence.objects.all().delete()
    CompteRendu.objects.all().delete()
    TypeTraitement.objects.all().delete()
    Examen.objects.all().delete()
    Equipement.objects.all().delete()
    Manipulateur.objects.all().delete()
    Radiologue.objects.all().delete()
    Patient.objects.all().delete()
    # Ne pas supprimer User car l'admin est nécessaire
    User.objects.filter(is_superuser=False).delete()
    
    print("Base de données nettoyée")

def create_users():
    print("Création des utilisateurs...")
    
    # Créer un admin
    if not User.objects.filter(username='admin').exists():
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@radiologie.sn',
            password='admin123',
            first_name='Admin',
            last_name='System',
            role='admin'
        )
        print("Admin créé")
    
    # Créer des radiologues sénégalais
    radiologues_data = [
        {'first_name': 'Moussa', 'last_name': 'Diop', 'specialite': 'Neuroradiologie', 'phone': '77 123 45 67'},
        {'first_name': 'Aïcha', 'last_name': 'Fall', 'specialite': 'Radiologie pédiatrique', 'phone': '78 234 56 78'},
        {'first_name': 'Omar', 'last_name': 'Sow', 'specialite': 'Imagerie musculo-squelettique', 'phone': '76 345 67 89'},
        {'first_name': 'Fatou', 'last_name': 'Ndiaye', 'specialite': 'Sénologie', 'phone': '70 456 78 90'},
        {'first_name': 'Ibrahima', 'last_name': 'Ba', 'specialite': 'Radiologie interventionnelle', 'phone': '77 567 89 01'},
    ]
    
    for r in radiologues_data:
        username = f"{r['first_name'].lower()}.{r['last_name'].lower()}"
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                email=f"{username}@radiologie.sn",
                password='radio123',
                first_name=r['first_name'],
                last_name=r['last_name'],
                phone=r['phone'],
                role='radiologue'
            )
            Radiologue.objects.create(
                user=user,
                specialite=r['specialite'],
                numero_ordre=f"RAD{random.randint(1000,9999)}",
                actif=True
            )
            print(f"Radiologue {r['first_name']} {r['last_name']} créé")
    
    # Créer des manipulateurs
    manipulateurs_data = [
        {'first_name': 'Mariama', 'last_name': 'Gueye', 'qualification': 'Manipulateur senior'},
        {'first_name': 'Papa', 'last_name': 'Sarr', 'qualification': 'Manipulateur IRM'},
        {'first_name': 'Aminata', 'last_name': 'Cissé', 'qualification': 'Manipulateur scanner'},
        {'first_name': 'Cheikh', 'last_name': 'Diouf', 'qualification': 'Manipulateur radio'},
        {'first_name': 'Rokhaya', 'last_name': 'Faye', 'qualification': 'Manipulateur mammographie'},
    ]
    
    for m in manipulateurs_data:
        username = f"{m['first_name'].lower()}.{m['last_name'].lower()}"
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                email=f"{username}@radiologie.sn",
                password='manip123',
                first_name=m['first_name'],
                last_name=m['last_name'],
                phone=f"77 {random.randint(100,999)} {random.randint(10,99)} {random.randint(10,99)}",
                role='manipulateur'
            )
            Manipulateur.objects.create(
                user=user,
                qualification=m['qualification'],
                numero_licence=f"LIC{random.randint(10000,99999)}",
                actif=True
            )
            print(f"Manipulateur {m['first_name']} {m['last_name']} créé")

def create_patients():
    print("\nCréation des patients...")
    
    patients_data = [
        {'first_name': 'Abdoulaye', 'last_name': 'Diallo', 'phone': '77 111 22 33', 'assurance': 'IPM', 'naissance': date(1985, 3, 15)},
        {'first_name': 'Maimouna', 'last_name': 'Ndiaye', 'phone': '78 222 33 44', 'assurance': 'CSS', 'naissance': date(1990, 7, 22)},
        {'first_name': 'Serigne', 'last_name': 'Fall', 'phone': '76 333 44 55', 'assurance': 'SUNU', 'naissance': date(1978, 11, 5)},
        {'first_name': 'Awa', 'last_name': 'Dieng', 'phone': '70 444 55 66', 'assurance': 'Privée', 'naissance': date(1982, 9, 18)},
        {'first_name': 'Bamba', 'last_name': 'Sow', 'phone': '77 555 66 77', 'assurance': 'IPM', 'naissance': date(1965, 5, 30)},
        {'first_name': 'Fatim', 'last_name': 'Sall', 'phone': '78 666 77 88', 'assurance': 'CSS', 'naissance': date(1995, 2, 10)},
        {'first_name': 'Ibrahima', 'last_name': 'Gueye', 'phone': '76 777 88 99', 'assurance': 'SUNU', 'naissance': date(1972, 12, 25)},
        {'first_name': 'Ndeye', 'last_name': 'Thiam', 'phone': '70 888 99 00', 'assurance': 'Privée', 'naissance': date(1988, 8, 8)},
        {'first_name': 'Ousmane', 'last_name': 'Diagne', 'phone': '77 999 00 11', 'assurance': 'IPM', 'naissance': date(1960, 4, 12)},
        {'first_name': 'Ramatoulaye', 'last_name': 'Ba', 'phone': '78 101 12 13', 'assurance': 'CSS', 'naissance': date(1992, 6, 28)},
        {'first_name': 'Samba', 'last_name': 'Kane', 'phone': '76 121 13 14', 'assurance': 'SUNU', 'naissance': date(1980, 1, 19)},
        {'first_name': 'Yacine', 'last_name': 'Faye', 'phone': '70 141 14 15', 'assurance': 'Privée', 'naissance': date(1975, 10, 3)},
    ]
    
    for p in patients_data:
        username = f"pat_{p['first_name'].lower()}.{p['last_name'].lower()}"
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                email=f"{p['first_name'].lower()}.{p['last_name'].lower()}@email.sn",
                password='patient123',
                first_name=p['first_name'],
                last_name=p['last_name'],
                phone=p['phone'],
                role='patient'
            )
            user.set_unusable_password()
            user.save()
            
            Patient.objects.create(
                user=user,
                date_naissance=p['naissance'],
                groupe_sanguin=random.choice(['A+', 'A-', 'B+', 'B-', 'O+', 'O-', 'AB+', 'AB-']),
                allergies=random.choice(['Aucune', 'Pénicilline', 'Iode', 'Latex', '']),
                antecedent_medicaux=random.choice(['', 'HTA', 'Diabète', 'Asthme', '']),
                medecin_traitant=f"Dr. {random.choice(['Diop', 'Fall', 'Ndiaye', 'Sow'])}",
                assurance=p['assurance'],
                numero_secu=f"1{random.randint(10,99)}{random.randint(100,999)}{random.randint(100,999)}"
            )
            print(f"Patient {p['first_name']} {p['last_name']} créé")

def create_equipements():
    print("\nCréation des équipements...")
    
    equipements = [
        {'nom': 'IRM 3T Siemens', 'type': 'IRM', 'marque': 'Siemens', 'modele': 'MAGNETOM Vida', 'statut': 'OPERATIONNEL'},
        {'nom': 'Scanner 128 barrettes', 'type': 'SCANNER', 'marque': 'GE', 'modele': 'Revolution', 'statut': 'OPERATIONNEL'},
        {'nom': 'Mammographe Hologic', 'type': 'MAMMO', 'marque': 'Hologic', 'modele': '3Dimensions', 'statut': 'OPERATIONNEL'},
        {'nom': 'Échographe Philips', 'type': 'ECHO', 'marque': 'Philips', 'modele': 'EPIQ 7', 'statut': 'OPERATIONNEL'},
        {'nom': 'Radiographie numérique', 'type': 'RADIO', 'marque': 'Siemens', 'modele': 'Ysio Max', 'statut': 'OPERATIONNEL'},
        {'nom': 'Densitomètre', 'type': 'DENSITO', 'marque': 'Hologic', 'modele': 'Horizon', 'statut': 'MAINTENANCE'},
    ]
    
    for e in equipements:
        if not Equipement.objects.filter(nom=e['nom']).exists():
            date_acq = date.today() - timedelta(days=random.randint(365, 1095))
            Equipement.objects.create(
                nom=e['nom'],
                type=e['type'],
                marque=e['marque'],
                modele=e['modele'],
                numero_serie=f"SN{random.randint(1000,9999)}-{random.randint(1000,9999)}",
                date_acquisition=date_acq,
                date_derniere_maintenance=date_acq + timedelta(days=random.randint(180, 360)),
                prochaine_maintenance=date.today() + timedelta(days=random.randint(30, 90)),
                statut=e['statut'],
                notes="Équipement calibré et opérationnel"
            )
            print(f"Équipement {e['nom']} créé")

def create_examens_types():
    print("\nCréation des types d'examens...")
    
    examens_data = [
        # IRM
        {'nom': 'IRM Cérébrale avec contraste', 'categorie': 'IRM_CEREBRALE', 'duree': 30, 'tarif': 150000, 'produit': True},
        {'nom': 'IRM Cérébrale sans contraste', 'categorie': 'IRM_CEREBRALE', 'duree': 25, 'tarif': 120000, 'produit': False},
        {'nom': 'IRM Rachis lombaire', 'categorie': 'IRM_RACHIS', 'duree': 25, 'tarif': 130000, 'produit': False},
        {'nom': 'IRM Rachis cervical', 'categorie': 'IRM_RACHIS', 'duree': 25, 'tarif': 130000, 'produit': False},
        {'nom': 'IRM Genou', 'categorie': 'IRM_ARTICULAIRE', 'duree': 20, 'tarif': 100000, 'produit': False},
        {'nom': 'IRM Épaule', 'categorie': 'IRM_ARTICULAIRE', 'duree': 20, 'tarif': 100000, 'produit': False},
        
        # Scanner
        {'nom': 'Scanner Cérébral', 'categorie': 'SCANNER_CRANE', 'duree': 15, 'tarif': 80000, 'produit': True},
        {'nom': 'Scanner Thoracique', 'categorie': 'SCANNER_THORAX', 'duree': 15, 'tarif': 85000, 'produit': True},
        {'nom': 'Scanner Abdominal', 'categorie': 'SCANNER_ABDOMEN', 'duree': 20, 'tarif': 90000, 'produit': True},
        
        # Radio
        {'nom': 'Radiographie Thorax', 'categorie': 'RADIO_THORAX', 'duree': 5, 'tarif': 15000, 'produit': False},
        {'nom': 'Radiographie Main', 'categorie': 'RADIO_OS', 'duree': 5, 'tarif': 12000, 'produit': False},
        {'nom': 'Radiographie Pied', 'categorie': 'RADIO_OS', 'duree': 5, 'tarif': 12000, 'produit': False},
        {'nom': 'Radiographie Bassin', 'categorie': 'RADIO_OS', 'duree': 8, 'tarif': 18000, 'produit': False},
        
        # Mammographie
        {'nom': 'Mammographie de dépistage', 'categorie': 'MAMMOGRAPHIE', 'duree': 10, 'tarif': 25000, 'produit': False},
        {'nom': 'Mammographie diagnostique', 'categorie': 'MAMMOGRAPHIE', 'duree': 15, 'tarif': 35000, 'produit': False},
        
        # Échographie
        {'nom': 'Échographie Abdominale', 'categorie': 'ECHO_ABDOMEN', 'duree': 15, 'tarif': 20000, 'produit': False},
        {'nom': 'Échographie Pelvienne', 'categorie': 'ECHO_PELVIS', 'duree': 15, 'tarif': 20000, 'produit': False},
        {'nom': 'Échographie Obstétricale', 'categorie': 'ECHO_ABDOMEN', 'duree': 20, 'tarif': 25000, 'produit': False},
        
        # Densitométrie
        {'nom': 'Densitométrie Osseuse', 'categorie': 'DENSITOMETRIE', 'duree': 10, 'tarif': 30000, 'produit': False},
    ]
    
    for e in examens_data:
        if not Examen.objects.filter(nom=e['nom']).exists():
            examen = Examen.objects.create(
                nom=e['nom'],
                categorie=e['categorie'],
                description=f"Examen {e['nom']} - Protocole standard",
                duree_estimee=e['duree'],
                tarif=Decimal(str(e['tarif'])),
                preparation="Jeûne de 4h" if 'Abdominal' in e['nom'] else "Aucune préparation spéciale",
                contre_indications="Grossesse" if 'Rayons' in e['nom'] else "Aucune",
                actif=True
            )
            print(f"Examen {e['nom']} créé")
            
            # Créer aussi comme TypeTraitement
            TypeTraitement.objects.create(
                nom=e['nom'],
                categorie=e['categorie'].split('_')[0],
                code_acte=f"{e['categorie'][:3]}{random.randint(100,999)}",
                tarif=Decimal(str(e['tarif'])),
                duree_estimee=e['duree'],
                produit_contraste=e['produit'],
                description=f"Traitement {e['nom']}",
                actif=True
            )

def create_rendezvous_factures():
    print("\nCréation des rendez-vous et factures...")
    
    patients = list(Patient.objects.all())
    radiologues = list(Radiologue.objects.filter(actif=True))
    manipulateurs = list(Manipulateur.objects.filter(actif=True))
    examens = list(Examen.objects.filter(actif=True))
    equipements = list(Equipement.objects.filter(statut='OPERATIONNEL'))
    
    if not all([patients, radiologues, manipulateurs, examens, equipements]):
        print("Données insuffisantes pour créer des rendez-vous")
        print(f"Patients: {len(patients)}, Radiologues: {len(radiologues)}, Manipulateurs: {len(manipulateurs)}, Examens: {len(examens)}, Equipements: {len(equipements)}")
        return
    
    statuts = ['termine', 'termine', 'termine', 'programme', 'confirme', 'annule']
    modes_paiement = ['especes', 'carte', 'cheque', 'virement', 'assurance']
    
    # Créer des rendez-vous sur les 3 derniers mois
    created_count = 0
    for i in range(60):  # 60 rendez-vous
        jour = date.today() - timedelta(days=random.randint(0, 90))
        heure = random.randint(8, 17)
        minute = random.choice([0, 15, 30, 45])
        
        patient = random.choice(patients)
        examen = random.choice(examens)
        radiologue = random.choice(radiologues)
        manipulateur = random.choice(manipulateurs)
        equipement = random.choice(equipements)
        statut = random.choice(statuts)
        
        # Calculer l'heure de fin
        duree = examen.duree_estimee
        heure_fin_heure = heure + (duree // 60)
        heure_fin_minute = minute + (duree % 60)
        if heure_fin_minute >= 60:
            heure_fin_heure += 1
            heure_fin_minute -= 60
        
        # Vérifier disponibilité
        if not RendezVous.objects.filter(
            equipement=equipement,
            date=jour,
            heure_debut=dtime(heure, minute)
        ).exists():
            
            rdv = RendezVous.objects.create(
                patient=patient,
                examen=examen,
                radiologue=radiologue,
                manipulateur=manipulateur,
                equipement=equipement,
                date=jour,
                heure_debut=dtime(heure, minute),
                heure_fin=dtime(heure_fin_heure, heure_fin_minute) if heure_fin_heure < 24 else dtime(23, 59),
                statut=statut,
                motif=examen.nom,
                besoin_specifique=random.choice(['', 'Patient anxieux', 'Claustrophobie', 'Mobilité réduite']),
                notes=f"Rendez-vous {examen.nom}"
            )
            created_count += 1
            
            # Si le rendez-vous est terminé, créer une facture
            if statut == 'termine':
                total = examen.tarif
                remise = Decimal(str(random.choice([0, 0, 0, 1000, 2000, 5000])))
                tva = total * Decimal('0.18')
                
                montant_assurance = total * Decimal('0.7') if patient.assurance in ['IPM', 'CSS'] else Decimal('0')
                
                facture = Facture.objects.create(
                    patient=patient,
                    rendezvous=rdv,
                    total_ht=total,
                    tva=tva,
                    total_ttc=total + tva - remise,
                    remise=remise,
                    montant_assurance=montant_assurance,
                    prise_en_charge_assurance=patient.assurance in ['IPM', 'CSS'],
                    assurance=patient.assurance if patient.assurance in ['IPM', 'CSS'] else ''
                )
                
                # Ajouter un paiement si réglé
                if random.random() > 0.3:
                    Paiement.objects.create(
                        facture=facture,
                        montant=facture.total_ttc,
                        mode=random.choice(modes_paiement),
                        reference=f"PAY{random.randint(1000,9999)}",
                        commentaire="Paiement complet"
                    )
                    facture.reglee = True
                    facture.save()
            
            if created_count % 10 == 0:
                print(f"  {created_count} rendez-vous créés...")
    
    print(f"Total: {created_count} rendez-vous créés")

def create_presences():
    print("\nCréation des présences...")
    
    # Supprimer toutes les présences existantes
    count = Presence.objects.count()
    if count > 0:
        Presence.objects.all().delete()
        print(f"{count} anciennes présences supprimées")
        time.sleep(1)  # Pause pour s'assurer que la suppression est effective
    
    personnels = list(User.objects.filter(role__in=['radiologue', 'manipulateur', 'secretaire']))
    created_count = 0
    
    for i in range(30):  # 30 jours de présence
        jour = date.today() - timedelta(days=i)
        # Pour chaque jour, créer une présence pour chaque personnel
        for personnel in personnels:
            # Vérifier si une présence existe déjà (double vérification)
            if not Presence.objects.filter(personnel=personnel, date=jour).exists():
                heure_arrivee = dtime(random.randint(7, 9), random.choice([0, 15, 30, 45]))
                heure_depart = dtime(random.randint(16, 19), random.choice([0, 15, 30, 45]))
                
                Presence.objects.create(
                    personnel=personnel,
                    date=jour,
                    heure_arrivee=heure_arrivee,
                    heure_depart=heure_depart,
                    present=random.random() > 0.1  # 10% d'absence
                )
                created_count += 1
    
    print(f"{created_count} nouvelles présences créées")

def create_interpretations():
    print("\nCréation des interprétations...")
    
    rendezvous_termines = RendezVous.objects.filter(statut='termine', interpretation__isnull=True)
    count = min(30, rendezvous_termines.count())
    created_count = 0
    
    for rdv in rendezvous_termines[:count]:
        Interpretation.objects.create(
            rendezvous=rdv,
            radiologue=rdv.radiologue,
            constatations=f"Examen {rdv.examen.nom} réalisé sans complication. Images de bonne qualité technique.",
            conclusion=f"Résultats dans les limites de la normale. {random.choice(['', 'Petite anomalie bénigne à surveiller'])}",
            recommandations=random.choice(['Aucune', 'Contrôle dans 6 mois', 'Consultation spécialiste']),
            score_birade=random.choice(['', '1', '2', '3']) if rdv.examen.categorie == 'MAMMOGRAPHIE' else '',
            mesure_principale=random.uniform(0.5, 5.0) if random.random() > 0.7 else None,
            signe=random.random() > 0.5
        )
        created_count += 1
    
    print(f"{created_count} interprétations créées")

if __name__ == '__main__':
    print("=" * 50)
    print("PEUPLEMENT DE LA BASE DE DONNÉES - CABINET RADIOLOGIE")
    print("=" * 50)
    
    # Demander confirmation avant de nettoyer
    print("\nCe script va SUPPRIMER toutes les données existantes et les recréer.")
    response = input("Voulez-vous continuer ? (oui/non) : ")
    if response.lower() != 'oui':
        print("Annulation.")
        exit()
    
    clear_all_data()
    create_users()
    create_patients()
    create_equipements()
    create_examens_types()
    create_rendezvous_factures()
    create_presences()
    create_interpretations()
    
    print("\n" + "=" * 50)
    print("PEUPLEMENT TERMINÉ AVEC SUCCÈS !")
    print("=" * 50)
    print(f"Patients: {Patient.objects.count()}")
    print(f"Radiologues: {Radiologue.objects.count()}")
    print(f"Manipulateurs: {Manipulateur.objects.count()}")
    print(f"Examens: {Examen.objects.count()}")
    print(f"Rendez-vous: {RendezVous.objects.count()}")
    print(f"Factures: {Facture.objects.count()}")
    print(f"Paiements: {Paiement.objects.count()}")
    print(f"Présences: {Presence.objects.count()}")
    print(f"Interprétations: {Interpretation.objects.count()}")
