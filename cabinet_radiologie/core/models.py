from django.db import models
from django.contrib.auth.models import AbstractUser
import datetime

class User(AbstractUser):
    EST_RADIOLOGUE = 'radiologue'
    EST_MANIPULATEUR = 'manipulateur'
    EST_SECRETAIRE = 'secretaire'
    EST_ADMIN = 'admin'
    EST_PATIENT = 'patient'
    ROLE_CHOICES = [
        (EST_RADIOLOGUE, 'Radiologue'),
        (EST_MANIPULATEUR, 'Manipulateur'),
        (EST_SECRETAIRE, 'Secrétaire'),
        (EST_ADMIN, 'Administrateur'),
        (EST_PATIENT, 'Patient'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=EST_PATIENT)
    phone = models.CharField(max_length=20, blank=True)
    adresse = models.TextField(blank=True)
    matricule = models.CharField(max_length=20, unique=True, blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.matricule and self.role in [self.EST_RADIOLOGUE, self.EST_MANIPULATEUR]:
            prefix = 'RAD' if self.role == self.EST_RADIOLOGUE else 'MAN'
            last = User.objects.filter(role=self.role).order_by('id').last()
            if last and last.matricule:
                last_num = int(last.matricule.split('-')[-1])
                new_num = last_num + 1
            else:
                new_num = 1
            self.matricule = f"{prefix}-{datetime.datetime.now().year}-{new_num:04d}"
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile')
    code_patient = models.CharField(max_length=20, unique=True, editable=False)
    date_naissance = models.DateField()
    groupe_sanguin = models.CharField(max_length=5, blank=True)
    allergies = models.TextField(blank=True)
    antecedent_medicaux = models.TextField(blank=True)
    medecin_traitant = models.CharField(max_length=100, blank=True)
    assurance = models.CharField(max_length=100, blank=True)
    numero_secu = models.CharField(max_length=50, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.code_patient:
            last = Patient.objects.all().order_by('id').last()
            if last:
                last_num = int(last.code_patient.split('-')[-1])
                new_num = last_num + 1
            else:
                new_num = 1
            self.code_patient = f"PAT-{datetime.datetime.now().year}-{new_num:04d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.code_patient}"

class Equipement(models.Model):
    TYPE_EQUIPEMENT = [
        ('IRM', 'IRM'),
        ('SCANNER', 'Scanner'),
        ('RADIO', 'Radiographie'),
        ('MAMMO', 'Mammographie'),
        ('ECHO', 'Échographe'),
        ('DENSITO', 'Densitométrie'),
    ]
    STATUT_EQUIPEMENT = [
        ('OPERATIONNEL', 'Opérationnel'),
        ('MAINTENANCE', 'En maintenance'),
        ('PANNE', 'En panne'),
        ('HS', 'Hors service'),
    ]
    nom = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=TYPE_EQUIPEMENT)
    marque = models.CharField(max_length=100)
    modele = models.CharField(max_length=100)
    numero_serie = models.CharField(max_length=50, unique=True)
    date_acquisition = models.DateField()
    date_derniere_maintenance = models.DateField(null=True, blank=True)
    prochaine_maintenance = models.DateField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_EQUIPEMENT, default='OPERATIONNEL')
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.get_type_display()} - {self.nom}"

class Examen(models.Model):
    CATEGORIE_EXAMEN = [
        ('IRM_CEREBRALE', 'IRM Cérébrale'),
        ('IRM_RACHIS', 'IRM Rachis'),
        ('IRM_ARTICULAIRE', 'IRM Articulaire'),
        ('SCANNER_THORAX', 'Scanner Thorax'),
        ('SCANNER_ABDOMEN', 'Scanner Abdomen'),
        ('SCANNER_CRANE', 'Scanner Crâne'),
        ('RADIO_THORAX', 'Radiographie Thorax'),
        ('RADIO_OS', 'Radiographie Os'),
        ('MAMMOGRAPHIE', 'Mammographie'),
        ('ECHO_ABDOMEN', 'Échographie Abdomen'),
        ('ECHO_PELVIS', 'Échographie Pelvis'),
        ('DENSITOMETRIE', 'Densitométrie'),
    ]
    nom = models.CharField(max_length=100, unique=True)
    categorie = models.CharField(max_length=50, choices=CATEGORIE_EXAMEN)
    description = models.TextField(blank=True)
    duree_estimee = models.IntegerField(help_text="Durée en minutes")
    tarif = models.DecimalField(max_digits=10, decimal_places=2)
    preparation = models.TextField(blank=True, help_text="Préparation nécessaire pour le patient")
    contre_indications = models.TextField(blank=True)
    actif = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nom} - {self.tarif} FCFA"

class Radiologue(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='radiologue_profile')
    specialite = models.CharField(max_length=100)
    numero_ordre = models.CharField(max_length=50)
    signature_electronique = models.ImageField(upload_to='signatures/', blank=True)
    actif = models.BooleanField(default=True)

    def __str__(self):
        return f"Dr. {self.user.last_name} - {self.specialite}"

class Manipulateur(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='manipulateur_profile')
    qualification = models.CharField(max_length=100)
    numero_licence = models.CharField(max_length=50)
    actif = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.qualification}"

class RendezVous(models.Model):
    STATUT_CHOICES = [
        ('programme', 'Programmé'),
        ('confirme', 'Confirmé'),
        ('arrive', 'Patient arrivé'),
        ('en_cours', 'Examen en cours'),
        ('termine', 'Terminé'),
        ('annule', 'Annulé'),
        ('reporte', 'Reporté'),
    ]
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='rendezvous')
    examen = models.ForeignKey(Examen, on_delete=models.CASCADE, related_name='rendezvous')
    radiologue = models.ForeignKey(Radiologue, on_delete=models.CASCADE, related_name='rendezvous', null=True, blank=True)
    manipulateur = models.ForeignKey(Manipulateur, on_delete=models.CASCADE, related_name='rendezvous')
    equipement = models.ForeignKey(Equipement, on_delete=models.CASCADE, related_name='rendezvous')
    date = models.DateField()
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='programme')
    motif = models.CharField(max_length=255, default="Consultation")
    notes = models.TextField(blank=True)
    besoin_specifique = models.TextField(blank=True, help_text="Besoin spécifique du patient")
    cree_le = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"RDV {self.patient} - {self.examen} - {self.date}"

    class Meta:
        ordering = ['date', 'heure_debut']

class CompteRendu(models.Model):
    rendezvous = models.OneToOneField(RendezVous, on_delete=models.CASCADE, related_name='compte_rendu')
    radiologue = models.ForeignKey(Radiologue, on_delete=models.CASCADE, related_name='comptes_rendus')
    date_redaction = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    indication = models.TextField(help_text="Indication de l'examen")
    technique = models.TextField(help_text="Technique utilisée")
    comparaison = models.TextField(blank=True, help_text="Examens précédents de comparaison")
    resultats = models.TextField(help_text="Description des résultats")
    conclusion = models.TextField(help_text="Conclusion diagnostique")
    recommandations = models.TextField(blank=True)
    
    document_pdf = models.FileField(upload_to='comptes_rendus/pdf/', blank=True)
    images = models.FileField(upload_to='comptes_rendus/images/', blank=True)
    
    signe = models.BooleanField(default=False)
    date_signature = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"CR - {self.rendezvous.patient} - {self.date_redaction.date()}"

class Facture(models.Model):
    numero_facture = models.CharField(max_length=20, unique=True, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='factures')
    rendezvous = models.OneToOneField(RendezVous, on_delete=models.SET_NULL, null=True, blank=True, related_name='facture')
    date_emission = models.DateField(auto_now_add=True)
    total_ht = models.DecimalField(max_digits=10, decimal_places=2)
    tva = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_ttc = models.DecimalField(max_digits=10, decimal_places=2)
    remise = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    montant_assurance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    montant_patient = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reglee = models.BooleanField(default=False)
    prise_en_charge_assurance = models.BooleanField(default=False)
    assurance = models.CharField(max_length=100, blank=True)

    def save(self, *args, **kwargs):
        if not self.numero_facture:
            last = Facture.objects.all().order_by('id').last()
            if last:
                last_num = int(last.numero_facture.split('-')[-1])
                new_num = last_num + 1
            else:
                new_num = 1
            self.numero_facture = f"FACT-{datetime.datetime.now().year}-{new_num:04d}"
        self.total_ttc = self.total_ht + self.tva - self.remise
        self.montant_patient = self.total_ttc - self.montant_assurance
        super().save(*args, **kwargs)

class Paiement(models.Model):
    MODE_CHOICES = [
        ('especes', 'Espèces'),
        ('carte', 'Carte bancaire'),
        ('cheque', 'Chèque'),
        ('virement', 'Virement'),
        ('assurance', 'Prise en charge assurance'),
    ]
    facture = models.ForeignKey(Facture, on_delete=models.CASCADE, related_name='paiements')
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    mode = models.CharField(max_length=20, choices=MODE_CHOICES)
    date_paiement = models.DateField(auto_now_add=True)
    reference = models.CharField(max_length=100, blank=True)
    commentaire = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        total_paye = self.facture.paiements.aggregate(total=models.Sum('montant'))['total'] or 0
        if total_paye >= self.facture.total_ttc:
            self.facture.reglee = True
            self.facture.save()

class Presence(models.Model):
    personnel = models.ForeignKey(User, on_delete=models.CASCADE, related_name='presences', limit_choices_to={'role__in': ['radiologue', 'manipulateur', 'secretaire']})
    date = models.DateField(auto_now_add=True)
    heure_arrivee = models.TimeField()
    heure_depart = models.TimeField(null=True, blank=True)
    present = models.BooleanField(default=True)

    class Meta:
        unique_together = ['personnel', 'date']

class TypeTraitement(models.Model):
    CATEGORIE_RADIOLOGIE = [
        ('IRM', 'IRM'),
        ('SCANNER', 'Scanner'),
        ('RADIO', 'Radiographie'),
        ('MAMMO', 'Mammographie'),
        ('ECHO', 'Échographie'),
        ('DENSITO', 'Densitométrie'),
        ('ANGIO', 'Angiographie'),
        ('FLUORO', 'Fluoroscopie'),
    ]
    
    nom = models.CharField(max_length=200)
    categorie = models.CharField(max_length=20, choices=CATEGORIE_RADIOLOGIE)
    description = models.TextField(blank=True)
    code_acte = models.CharField(max_length=50, unique=True, help_text="Code de l'acte médical")
    tarif = models.DecimalField(max_digits=10, decimal_places=2)
    duree_estimee = models.IntegerField(help_text="Durée en minutes")
    preparation = models.TextField(blank=True, help_text="Préparation nécessaire pour le patient")
    contre_indications = models.TextField(blank=True)
    materiel_necessaire = models.TextField(blank=True)
    produit_contraste = models.BooleanField(default=False, help_text="Nécessite un produit de contraste")
    actif = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.nom} - {self.tarif} FCFA"
    
    class Meta:
        verbose_name = "Type de traitement"
        verbose_name_plural = "Types de traitements"

class ProtocoleExamen(models.Model):
    nom = models.CharField(max_length=200)
    type_traitement = models.ForeignKey(TypeTraitement, on_delete=models.CASCADE, related_name='protocoles')
    description = models.TextField()
    parametres_techniques = models.JSONField(default=dict, help_text="Paramètres sous forme JSON")
    dose_radiation = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    temps_acquisition = models.IntegerField(help_text="Temps d'acquisition en secondes")
    actif = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.type_traitement.nom} - {self.nom}"

class Interpretation(models.Model):
    rendezvous = models.OneToOneField(RendezVous, on_delete=models.CASCADE, related_name='interpretation')
    radiologue = models.ForeignKey(Radiologue, on_delete=models.CASCADE, related_name='interpretations')
    date_interpretation = models.DateTimeField(auto_now_add=True)
    
    # Résultats de l'examen
    constatations = models.TextField(help_text="Constatations radiologiques")
    conclusion = models.TextField(help_text="Conclusion diagnostique")
    recommandations = models.TextField(blank=True)
    
    # Échelles de mesure
    score_birade = models.CharField(max_length=20, blank=True, help_text="Score BIRADS pour mammographie")
    score_tirard = models.CharField(max_length=20, blank=True, help_text="Score TIRARD pour IRM")
    mesure_principale = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    
    # Comptes rendus structurés
    compte_rendu_pdf = models.FileField(upload_to='comptes_rendus/', blank=True)
    images_cles = models.FileField(upload_to='images_cles/', blank=True)
    
    signe = models.BooleanField(default=False)
    date_signature = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Interprétation - {self.rendezvous.patient} - {self.date_interpretation.date()}"
