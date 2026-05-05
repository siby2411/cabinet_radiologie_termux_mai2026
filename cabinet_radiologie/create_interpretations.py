#!/usr/bin/env python
import os
import django
import random
from datetime import date

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cabinet_radiologie.settings')
django.setup()

from core.models import RendezVous, Interpretation, Radiologue

def create_interpretations():
    print("=" * 50)
    print("CRÉATION DES INTERPRÉTATIONS")
    print("=" * 50)
    
    # Récupérer les rendez-vous terminés sans interprétation
    rendezvous_termines = RendezVous.objects.filter(statut='termine', interpretation__isnull=True)
    total_disponibles = rendezvous_termines.count()
    
    print(f"Rendez-vous terminés sans interprétation: {total_disponibles}")
    
    if total_disponibles == 0:
        print("Aucune interprétation à créer")
        return
    
    # En créer 30 maximum
    a_creer = min(30, total_disponibles)
    created_count = 0
    
    for rdv in rendezvous_termines[:a_creer]:
        # Récupérer le radiologue (ou en prendre un au hasard)
        radiologue = rdv.radiologue
        if not radiologue:
            radiologue = Radiologue.objects.first()
        
        # Messages types selon le type d'examen
        constatations_types = {
            'IRM': "Examen IRM réalisé selon protocole standard. Images de bonne qualité technique. ",
            'SCANNER': "Examen scanographique réalisé avec injection de produit de contraste. ",
            'RADIO': "Radiographie standard réalisée sans particularité technique. ",
            'MAMMO': "Mammographie bilatérale réalisée. Clichés de bonne qualité. ",
            'ECHO': "Échographie réalisée en temps réel. Bonne visualisation des structures. ",
        }
        
        # Déterminer la catégorie
        categorie = rdv.examen.categorie.split('_')[0] if '_' in rdv.examen.categorie else rdv.examen.categorie
        
        constatations = constatations_types.get(categorie, "Examen réalisé dans des conditions standards. ")
        
        # Ajouter des détails aléatoires
        details = [
            "Pas d'anomalie significative détectée.",
            "Présence de quelques artefacts liés aux mouvements du patient.",
            "Images limitées par la corpulence du patient.",
            "Examen comparé aux précédents, stabilité des lésions.",
            "Découverte fortuite d'une anomalie nécessitant un complément.",
        ]
        
        conclusions = [
            "Examen normal.",
            "Résultats dans les limites de la normale.",
            "Anomalie bénigne à surveiller.",
            "Lésion suspecte nécessitant une biopsie.",
            "Processus inflammatoire en cours.",
        ]
        
        recommandations = [
            "Aucune",
            "Contrôle dans 6 mois",
            "Contrôle dans 1 an",
            "Consultation spécialiste",
            "IRM de complément",
        ]
        
        Interpretation.objects.create(
            rendezvous=rdv,
            radiologue=radiologue,
            constatations=constatations + random.choice(details),
            conclusion=random.choice(conclusions),
            recommandations=random.choice(recommandations),
            score_birade=random.choice(['', '1', '2', '3', '4']) if 'MAMMO' in rdv.examen.categorie else '',
            mesure_principale=round(random.uniform(0.5, 5.0), 2) if random.random() > 0.5 else None,
            signe=random.random() > 0.3
        )
        created_count += 1
        
        if created_count % 5 == 0:
            print(f"  {created_count} interprétations créées...")
    
    print(f"\n{created_count} interprétations créées avec succès")
    print(f"Total dans la base: {Interpretation.objects.count()}")

if __name__ == '__main__':
    create_interpretations()
