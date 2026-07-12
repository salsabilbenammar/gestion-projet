from rest_framework import serializers

from apps.organization.models import Continent, Country, Department, Poste, WorkLocation


class PosteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Poste
        fields = ('id', 'name', 'department')


class DepartmentSerializer(serializers.ModelSerializer):
    postes = PosteSerializer(many=True, read_only=True)

    class Meta:
        model = Department
        fields = ('id', 'name', 'postes')


class DepartmentWriteSerializer(serializers.ModelSerializer):
    postes = serializers.ListField(
        child=serializers.CharField(max_length=255),
        write_only=True,
        required=False,
        help_text='List of position names to create for this department.',
    )

    class Meta:
        model = Department
        fields = ('id', 'name', 'postes')

    def create(self, validated_data):
        poste_names = validated_data.pop('postes', [])
        department = Department.objects.create(**validated_data)
        Poste.objects.bulk_create(
            [Poste(department=department, name=name) for name in poste_names]
        )
        return department

    def update(self, instance, validated_data):
        poste_names = validated_data.pop('postes', None)
        instance.name = validated_data.get('name', instance.name)
        instance.save()
        if poste_names is not None:
            instance.postes.all().delete()
            Poste.objects.bulk_create(
                [Poste(department=instance, name=name) for name in poste_names]
            )
        return instance


class WorkLocationSerializer(serializers.ModelSerializer):
    label = serializers.CharField(read_only=True)

    class Meta:
        model = WorkLocation
        fields = ('id', 'company_name', 'city', 'country', 'label')


class CountrySerializer(serializers.ModelSerializer):
    sites = WorkLocationSerializer(many=True, read_only=True)

    class Meta:
        model = Country
        fields = ('id', 'name', 'continent', 'sites')


class CountryListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ('id', 'name', 'continent')


class ContinentSerializer(serializers.ModelSerializer):
    countries = CountryListSerializer(many=True, read_only=True)

    class Meta:
        model = Continent
        fields = ('id', 'name', 'countries')
