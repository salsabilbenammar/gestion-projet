from django.contrib import admin

from .models import Continent, Country, Department, Poste, WorkLocation


class PosteInline(admin.TabularInline):
    model = Poste
    extra = 1


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'postes_count')
    search_fields = ('name',)
    inlines = [PosteInline]

    @admin.display(description='Nb postes')
    def postes_count(self, obj):
        return obj.postes.count()


@admin.register(Poste)
class PosteAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'department')
    list_filter = ('department',)
    search_fields = ('name', 'department__name')


class CountryInline(admin.TabularInline):
    model = Country
    extra = 0


class WorkLocationInline(admin.TabularInline):
    model = WorkLocation
    extra = 1


@admin.register(Continent)
class ContinentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'countries_count')
    search_fields = ('name',)
    inlines = [CountryInline]

    @admin.display(description='Nb pays')
    def countries_count(self, obj):
        return obj.countries.count()


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'continent', 'sites_count')
    list_filter = ('continent',)
    search_fields = ('name', 'continent__name')
    inlines = [WorkLocationInline]

    @admin.display(description='Nb sites')
    def sites_count(self, obj):
        return obj.sites.count()


@admin.register(WorkLocation)
class WorkLocationAdmin(admin.ModelAdmin):
    list_display = ('id', 'company_name', 'city', 'country')
    list_filter = ('country__continent', 'country')
    search_fields = ('company_name', 'city', 'country__name')
