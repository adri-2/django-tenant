from rest_framework import serializers
from .models import Client, Domain
import random


class ClientSerializerDetail(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = "__all__"


class DomainSerializerDetail(serializers.ModelSerializer):
    class Meta:
        model = Domain
        fields = "__all__"


class ClientSerializer(serializers.ModelSerializer):
    domain = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = Client
        fields = ["name", "domain"]

    def create(self, validated_data):
        name_client = validated_data.get("name")
        custom_domain = validated_data.get("domain")

        if not name_client:
            raise serializers.ValidationError("Le nom du client est requis.")

        # Générer un schema_name unique
        id_random = random.randint(1, 9999)
        schema_name_client = f"{name_client.lower().replace(' ', '-')}{id_random}"

        # Créer le client (tenant)
        client = Client.objects.create(name=name_client, schema_name=schema_name_client)

        # Générer le domaine (si aucun domaine fourni, fallback = localhost)
        domain_name_client = custom_domain or f"{schema_name_client}.localhost"

        Domain.objects.create(domain=domain_name_client, tenant=client, is_primary=True)

        return client
