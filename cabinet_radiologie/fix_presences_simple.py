#!/usr/bin/env python
import os
import django
import random
import time
from datetime import date, timedelta, time as dtime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cabinet_radiologie.settings')
django.setup()

from core.models import User, Presence
from django.db import IntegrityError

def create_presences_simple():
    print("=" * 50)
    print("CRÉATION SIMPLE DES PRÉSENCES")
    print("=" * 50)
    
    # Supprimer toutes les présences existantes
    count = Presence.objects.count()
    if count > 0:
        Presence.objects.all().delete()
        print(f"{count} présences supprimées")
        time.sleep(1)
    
    personnels = list(User.objects.filter(role__in=['radiologue', 'manipulateur', 'secretaire']))
    print(f"Personnel: {len(personnels)} personnes")
    
    jours = 30
    created = 0
    errors = 0
    
    for i in range(jours):
        jour = date.today() - timedelta(days=i)
        print(f"\nJour {i+1}: {jour}")
        
        for personnel in personnels:
            try:
                heure_arrivee = dtime(random.randint(7, 9), random.choice([0, 15, 30, 45]))
                heure_depart = dtime(random.randint(16, 19), random.choice([0, 15, 30, 45]))
                
                Presence.objects.create(
                    personnel=personnel,
                    date=jour,
                    heure_arrivee=heure_arrivee,
                    heure_depart=heure_depart,
                    present=random.random() > 0.1
                )
                created += 1
                print(f"  ✓ {personnel.username} - {heure_arrivee} -> {heure_depart}")
                
            except IntegrityError:
                errors += 1
                print(f"  ✗ {personnel.username} - déjà existant")
                continue
    
    print("\n" + "=" * 50)
    print(f"RÉSULTAT: {created} présences créées, {errors} erreurs")
    print(f"Total en base: {Presence.objects.count()}")

if __name__ == '__main__':
    create_presences_simple()
