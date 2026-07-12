/**
 * Cascade workplace pour formulaire projet :
 * continent → pays → site LEONI
 */
(function () {
  function fillSelect(selectEl, items, selectedId, labelFn) {
    selectEl.innerHTML = '<option value="">---------</option>';
    items.forEach((item) => {
      const option = document.createElement('option');
      option.value = item.id;
      option.textContent = labelFn(item);
      if (String(selectedId) === String(item.id)) option.selected = true;
      selectEl.appendChild(option);
    });
  }

  async function fetchList(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error('API error: ' + url);
    const data = await response.json();
    return data.results || data;
  }

  const continentSelect = document.getElementById('id_continent');
  const countrySelect = document.getElementById('id_country');
  const locationSelect = document.getElementById('id_work_location');
  if (!continentSelect || !countrySelect || !locationSelect) return;

  const initialCountry = countrySelect.value;
  const initialLocation = locationSelect.value;

  async function loadCountries(continentId, selectedCountryId) {
    countrySelect.innerHTML = '<option value="">---------</option>';
    locationSelect.innerHTML = '<option value="">---------</option>';
    if (!continentId) return;
    const countries = await fetchList(`/api/v1/countries/?continent=${continentId}`);
    fillSelect(countrySelect, countries, selectedCountryId, (c) => c.name);
  }

  async function loadLocations(countryId, selectedLocationId) {
    locationSelect.innerHTML = '<option value="">---------</option>';
    if (!countryId) return;
    const locations = await fetchList(`/api/v1/locations/?country=${countryId}`);
    fillSelect(
      locationSelect,
      locations,
      selectedLocationId,
      (loc) => loc.label || `${loc.company_name} — ${loc.city}`
    );
  }

  continentSelect.addEventListener('change', function () {
    loadCountries(this.value, null);
  });
  countrySelect.addEventListener('change', function () {
    loadLocations(this.value, null);
  });

  if (continentSelect.value) {
    loadCountries(continentSelect.value, initialCountry).then(() => {
      if (initialCountry) loadLocations(initialCountry, initialLocation);
    });
  }
})();
