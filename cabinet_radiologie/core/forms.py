from django import forms
from .models import *

class PatientForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, label="Prénom")
    last_name = forms.CharField(max_length=150, label="Nom")
    phone = forms.CharField(max_length=20, label="Téléphone", required=False)
    email = forms.EmailField(label="Email", required=False)

    class Meta:
        model = Patient
        fields = ['date_naissance', 'groupe_sanguin', 'allergies', 'antecedent_medicaux', 
                  'medecin_traitant', 'assurance', 'numero_secu']
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date'}),
        }

    def save(self, commit=True):
        # Créer l'utilisateur d'abord
        user = User.objects.create_user(
            username=self.cleaned_data['email'] or f"patient_{self.cleaned_data['first_name'].lower()}.{self.cleaned_data['last_name'].lower()}",
            email=self.cleaned_data['email'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name'],
            phone=self.cleaned_data['phone'],
            role='patient'
        )
        user.set_unusable_password()
        user.save()
        
        # Ensuite créer le patient avec l'utilisateur
        self.instance.user = user
        return super().save(commit)

class RadiologueForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, label="Prénom")
    last_name = forms.CharField(max_length=150, label="Nom")
    phone = forms.CharField(max_length=20, label="Téléphone", required=False)
    email = forms.EmailField(label="Email", required=False)

    class Meta:
        model = Radiologue
        fields = ['specialite', 'numero_ordre', 'signature_electronique']

    def save(self, commit=True):
        # Créer l'utilisateur
        user = User.objects.create_user(
            username=self.cleaned_data['email'] or f"radio_{self.cleaned_data['first_name'].lower()}.{self.cleaned_data['last_name'].lower()}",
            email=self.cleaned_data['email'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name'],
            phone=self.cleaned_data['phone'],
            role='radiologue'
        )
        user.set_password('radio123')
        user.save()
        
        # Créer le radiologue
        self.instance.user = user
        return super().save(commit)

class ManipulateurForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, label="Prénom")
    last_name = forms.CharField(max_length=150, label="Nom")
    phone = forms.CharField(max_length=20, label="Téléphone", required=False)
    email = forms.EmailField(label="Email", required=False)

    class Meta:
        model = Manipulateur
        fields = ['qualification', 'numero_licence']

    def save(self, commit=True):
        # Créer l'utilisateur
        user = User.objects.create_user(
            username=self.cleaned_data['email'] or f"manip_{self.cleaned_data['first_name'].lower()}.{self.cleaned_data['last_name'].lower()}",
            email=self.cleaned_data['email'],
            first_name=self.cleaned_data['first_name'],
            last_name=self.cleaned_data['last_name'],
            phone=self.cleaned_data['phone'],
            role='manipulateur'
        )
        user.set_password('manip123')
        user.save()
        
        # Créer le manipulateur
        self.instance.user = user
        return super().save(commit)

class ExamenForm(forms.ModelForm):
    class Meta:
        model = Examen
        fields = '__all__'

class RendezVousForm(forms.ModelForm):
    class Meta:
        model = RendezVous
        fields = ['patient', 'examen', 'radiologue', 'manipulateur', 'equipement', 
                  'date', 'heure_debut', 'heure_fin', 'motif', 'notes', 'besoin_specifique']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'heure_debut': forms.TimeInput(attrs={'type': 'time'}),
            'heure_fin': forms.TimeInput(attrs={'type': 'time'}),
        }

class EquipementForm(forms.ModelForm):
    class Meta:
        model = Equipement
        fields = '__all__'
        widgets = {
            'date_acquisition': forms.DateInput(attrs={'type': 'date'}),
            'date_derniere_maintenance': forms.DateInput(attrs={'type': 'date'}),
            'prochaine_maintenance': forms.DateInput(attrs={'type': 'date'}),
        }

class FactureForm(forms.ModelForm):
    class Meta:
        model = Facture
        fields = ['patient', 'rendezvous', 'total_ht', 'tva', 'remise', 'montant_assurance', 'prise_en_charge_assurance', 'assurance']

class PaiementForm(forms.ModelForm):
    class Meta:
        model = Paiement
        fields = ['facture', 'montant', 'mode', 'reference', 'commentaire']

class PresenceForm(forms.ModelForm):
    class Meta:
        model = Presence
        fields = ['personnel', 'heure_arrivee', 'heure_depart', 'present']
        widgets = {
            'heure_arrivee': forms.TimeInput(attrs={'type': 'time'}),
            'heure_depart': forms.TimeInput(attrs={'type': 'time'}),
        }

class CompteRenduForm(forms.ModelForm):
    class Meta:
        model = CompteRendu
        fields = ['indication', 'technique', 'comparaison', 'resultats', 'conclusion', 'recommandations', 'document_pdf', 'images']
