#!/usr/bin/env python
import os
import django
import random
from datetime import date, timedelta, datetime, time as dtime
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cabinet_radiologie.settings')
django.setup()

from core.models import (
    User, Patient, Radiologue, Manipulateur, Equipement, 
    Examen, TypeTraitement, RendezVous, Facture, Paiement,
    Presence, CompteRendu, Interpretation
)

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
    
    created_count = 0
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
            created_count += 1
            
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
            print(f"  Examen créé: {e['nom']}")
    
    print(f"Total: {created_count} examens créés")
    print(f"Examens dans la base: {Examen.objects.count()}")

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
    
    created_count = 0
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
            created_count += 1
            print(f"  Équipement créé: {e['nom']}")
    
    print(f"Total: {created_count} équipements créés")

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
        
        if heure_fin_heure < 24:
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
                    heure_fin=dtime(heure_fin_heure, heure_fin_minute),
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
    
    # Supprimer les présences existantes
    Presence.objects.all().delete()
    
    personnels = list(User.objects.filter(role__in=['radiologue', 'manipulateur', 'secretaire']))
    created_count = 0
    
    for i in range(30):  # 30 jours de présence
        jour = date.today() - timedelta(days=i)
        for personnel in personnels:
            heure_arrivee = dtime(random.randint(7, 9), random.choice([0, 15, 30, 45]))
            heure_depart = dtime(random.randint(16, 19), random.choice([0, 15, 30, 45]))
            
            Presence.objects.create(
                personnel=personnel,
                date=jour,
                heure_arrivee=heure_arrivee,
                heure_depart=heure_depart,
                present=random.random() > 0.1
            )
            created_count += 1
    
    print(f"{created_count} présences créées")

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
    print("CONTINUATION DU PEUPLEMENT - CABINET RADIOLOGIE")
    print("=" * 50)
    
    print(f"\nÉtat actuel:")
    print(f"Patients: {Patient.objects.count()}")
    print(f"Radiologues: {Radiologue.objects.count()}")
    print(f"Manipulateurs: {Manipulateur.objects.count()}")
    print(f"Examens: {Examen.objects.count()}")
    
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
    print(f"Équipements: {Equipement.objects.count()}")
    print(f"Rendez-vous: {RendezVous.objects.count()}")
    print(f"Factures: {Facture.objects.count()}")
    print(f"Paiements: {Paiement.objects.count()}")
    print(f"Présences: {Presence.objects.count()}")
    print(f"Interprétations: {Interpretation.objects.count()}")
