/* ============================================================
   PolarOps — location_map.js
   Interactive Leaflet coordinate picker & station overview maps
   ============================================================ */

(function () {
  function parseCoordinate(raw) {
    if (raw === null || raw === undefined) return null;
    const text = String(raw).trim().toUpperCase();
    if (!text) return null;

    const match = text.match(/^([+-]?\d+(?:\.\d+)?)\s*°?\s*([NSEW])?$/);
    if (!match) return null;

    let num = parseFloat(match[1]);
    if (!Number.isFinite(num)) return null;

    const dir = match[2];
    if (dir === 'S' || dir === 'W') {
      num = -Math.abs(num);
    } else if (dir === 'N' || dir === 'E') {
      num = Math.abs(num);
    }
    return num;
  }

  function isValidLatLng(lat, lng) {
    return (
      lat !== null &&
      lng !== null &&
      Number.isFinite(lat) &&
      Number.isFinite(lng) &&
      lat >= -90 &&
      lat <= 90 &&
      lng >= -180 &&
      lng <= 180
    );
  }

  function createPolarMarkerIcon(color) {
    const fill = color || '#15803D';
    return L.divIcon({
      className: 'polarops-map-pin',
      html:
        '<div style="width:20px;height:20px;background:' +
        fill +
        ';border:3px solid #ffffff;border-radius:50%;box-shadow:0 2px 6px rgba(0,0,0,0.45);"></div>',
      iconSize: [20, 20],
      iconAnchor: [10, 10],
      popupAnchor: [0, -10],
    });
  }

  function createBaseTileLayer(map) {
    let switchedToFallback = false;
    const primary = L.tileLayer(
      'https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}',
      {
        attribution: 'Tiles &copy; Esri &mdash; Source: Esri, DeLorme, NAVTEQ, USGS, OpenStreetMap contributors',
        maxZoom: 18,
      }
    );
    primary.on('tileerror', () => {
      if (switchedToFallback) return;
      switchedToFallback = true;
      map.removeLayer(primary);
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors',
        maxZoom: 18,
      }).addTo(map);
    });
    primary.addTo(map);
  }

  function escapeHtml(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function initLocationPickers() {
    if (typeof L === 'undefined') return;

    document.querySelectorAll('[data-location-picker]').forEach((root) => {
      const latInput = document.getElementById(root.dataset.latInput);
      const lngInput = document.getElementById(root.dataset.lngInput);
      const nameInput = root.dataset.nameInput ? document.getElementById(root.dataset.nameInput) : null;
      const regionInput = root.dataset.regionInput ? document.getElementById(root.dataset.regionInput) : null;

      const panel = root.querySelector('[data-map-panel]');
      const canvas = root.querySelector('[data-map-canvas]');
      const readout = root.querySelector('[data-map-readout]');
      const statusEl = root.querySelector('[data-map-status]');
      const searchInput = root.querySelector('[data-map-search]');
      const searchBtn = root.querySelector('[data-map-search-btn]');
      const gpsBtn = root.querySelector('[data-map-gps]');
      const collapseBtn = root.querySelector('[data-map-collapse-btn]');
      const presetBtns = root.querySelectorAll('[data-map-preset]');

      if (!latInput || !lngInput || !canvas) return;

      let map = null;
      let marker = null;

      function setStatus(msg, isError) {
        if (!statusEl) return;
        if (!msg) {
          statusEl.classList.add('hidden');
          statusEl.textContent = '';
          return;
        }
        statusEl.textContent = msg;
        statusEl.classList.remove('hidden', 'text-[#B91C1C]', 'dark:text-[#FCA5A5]', 'text-[#0F766E]', 'dark:text-[#5EEAD4]');
        if (isError) {
          statusEl.classList.add('text-[#B91C1C]', 'dark:text-[#FCA5A5]');
        } else {
          statusEl.classList.add('text-[#0F766E]', 'dark:text-[#5EEAD4]');
        }
      }

      function updateReadout(lat, lng) {
        if (!readout) return;
        if (isValidLatLng(lat, lng)) {
          readout.textContent = lat.toFixed(6) + ', ' + lng.toFixed(6);
        } else {
          readout.textContent = 'No coordinates selected';
        }
      }

      function placeOrMoveMarker(lat, lng, shouldCenter, zoomLevel) {
        if (!isValidLatLng(lat, lng) || !map) return;
        if (!marker) {
          marker = L.marker([lat, lng], {
            draggable: true,
            icon: createPolarMarkerIcon('#15803D'),
          }).addTo(map);
          marker.on('dragend', (e) => {
            const pos = e.target.getLatLng();
            applyCoordinates(pos.lat, pos.lng, false);
          });
        } else {
          marker.setLatLng([lat, lng]);
        }
        if (shouldCenter) {
          map.setView([lat, lng], zoomLevel || Math.max(map.getZoom(), 6), { animate: true });
        }
        updateReadout(lat, lng);
      }

      function applyCoordinates(lat, lng, shouldCenter, zoomLevel) {
        if (!isValidLatLng(lat, lng)) return;
        const fixedLat = lat.toFixed(6);
        const fixedLng = lng.toFixed(6);
        latInput.value = fixedLat;
        lngInput.value = fixedLng;
        placeOrMoveMarker(parseFloat(fixedLat), parseFloat(fixedLng), shouldCenter, zoomLevel);
      }

      function ensureMapInitialized() {
        if (map) {
          setTimeout(() => map.invalidateSize(), 60);
          return;
        }
        const initialLat = parseCoordinate(latInput.value);
        const initialLng = parseCoordinate(lngInput.value);
        const hasInitial = isValidLatLng(initialLat, initialLng);
        const defaultCenter = hasInitial ? [initialLat, initialLng] : [78.9235, 11.9099];
        const defaultZoom = hasInitial ? 7 : 3;

        map = L.map(canvas, {
          center: defaultCenter,
          zoom: defaultZoom,
          scrollWheelZoom: true,
        });

        createBaseTileLayer(map);

        map.on('click', (e) => {
          applyCoordinates(e.latlng.lat, e.latlng.lng, false);
          setStatus('Coordinates selected from map.', false);
        });

        if (hasInitial) {
          placeOrMoveMarker(initialLat, initialLng, false, defaultZoom);
        } else {
          updateReadout(null, null);
        }

        setTimeout(() => map.invalidateSize(), 120);
      }

      if (panel && !panel.classList.contains('hidden')) {
        ensureMapInitialized();
      }

      if (collapseBtn && panel) {
        collapseBtn.addEventListener('click', () => {
          const opening = panel.classList.contains('hidden');
          panel.classList.toggle('hidden');
          collapseBtn.textContent = opening ? 'Hide Map' : 'Show Map';
          collapseBtn.setAttribute('aria-expanded', String(opening));
          if (opening) ensureMapInitialized();
        });
      }

      // Sync manual lat/lng typing -> map pin
      const syncFromInputs = () => {
        const lat = parseCoordinate(latInput.value);
        const lng = parseCoordinate(lngInput.value);
        if (isValidLatLng(lat, lng)) {
          if (map) placeOrMoveMarker(lat, lng, true);
          updateReadout(lat, lng);
        }
      };
      latInput.addEventListener('change', syncFromInputs);
      lngInput.addEventListener('change', syncFromInputs);

      // Quick-jump preset buttons
      presetBtns.forEach((btn) => {
        btn.addEventListener('click', () => {
          ensureMapInitialized();
          const lat = parseFloat(btn.dataset.lat);
          const lng = parseFloat(btn.dataset.lng);
          applyCoordinates(lat, lng, true, 6);
          if (regionInput && !regionInput.value.trim() && btn.dataset.region) {
            regionInput.value = btn.dataset.region;
          }
          setStatus('Centered on ' + btn.textContent.trim() + '.', false);
        });
      });

      // GPS location button
      if (gpsBtn) {
        gpsBtn.addEventListener('click', () => {
          if (!navigator.geolocation) {
            setStatus('Geolocation is not supported by your browser.', true);
            return;
          }
          if (panel && panel.classList.contains('hidden') && collapseBtn) {
            collapseBtn.click();
          } else {
            ensureMapInitialized();
          }
          setStatus('Acquiring GPS coordinates...', false);
          navigator.geolocation.getCurrentPosition(
            (pos) => {
              applyCoordinates(pos.coords.latitude, pos.coords.longitude, true, 12);
              setStatus('GPS coordinates applied.', false);
            },
            (err) => {
              setStatus(err.message || 'Unable to retrieve device location.', true);
            },
            { timeout: 10000 }
          );
        });
      }

      // Backend-proxied geocoding search (avoids browser 403 User-Agent blocks)
      async function runPlaceSearch() {
        const q = searchInput ? searchInput.value.trim() : '';
        if (!q) return;
        ensureMapInitialized();
        setStatus('Searching location...', false);
        try {
          const url = '/api/geocode/?q=' + encodeURIComponent(q);
          const res = await fetch(url, { headers: { Accept: 'application/json' } });
          if (!res.ok) throw new Error('Search service unavailable');
          const payload = await res.json();
          const results = payload.results || [];
          if (!results.length) {
            setStatus('No matching location found. Try clicking directly on the map.', true);
            return;
          }
          const hit = results[0];
          const lat = parseFloat(hit.lat);
          const lng = parseFloat(hit.lon);
          applyCoordinates(lat, lng, true, 8);
          if (nameInput && !nameInput.value.trim()) {
            nameInput.value = hit.display_name.split(',')[0].trim();
          }
          if (regionInput && !regionInput.value.trim()) {
            const parts = hit.display_name.split(',').map((p) => p.trim()).filter(Boolean);
            regionInput.value = parts.slice(0, 2).join(', ');
          }
          setStatus('Found: ' + hit.display_name, false);
        } catch (err) {
          setStatus('Unable to reach search service; click on the map to set coordinates.', true);
        }
      }

      if (searchBtn) searchBtn.addEventListener('click', runPlaceSearch);
      if (searchInput) {
        searchInput.addEventListener('keydown', (e) => {
          if (e.key === 'Enter') {
            e.preventDefault();
            runPlaceSearch();
          }
        });
      }
    });
  }

  function initOverviewMaps() {
    if (typeof L === 'undefined') return;

    document.querySelectorAll('[data-locations-map]').forEach((container) => {
      const dataId = container.dataset.locationsScript;
      const scriptEl = dataId ? document.getElementById(dataId) : null;
      if (!scriptEl) return;

      let locations = [];
      try {
        locations = JSON.parse(scriptEl.textContent || '[]');
      } catch (e) {
        return;
      }

      const validPoints = [];
      locations.forEach((loc) => {
        const lat = parseCoordinate(loc.latitude);
        const lng = parseCoordinate(loc.longitude);
        if (isValidLatLng(lat, lng)) {
          validPoints.push({ loc, lat, lng });
        }
      });

      const defaultCenter = validPoints.length ? [validPoints[0].lat, validPoints[0].lng] : [78.9235, 11.9099];
      const map = L.map(container, {
        center: defaultCenter,
        zoom: validPoints.length === 1 ? 7 : 2,
        scrollWheelZoom: true,
      });

      createBaseTileLayer(map);

      const coords = [];
      validPoints.forEach(({ loc, lat, lng }) => {
        coords.push([lat, lng]);
        const marker = L.marker([lat, lng], {
          icon: createPolarMarkerIcon('#14532D'),
        }).addTo(map);

        const popupHtml =
          '<div style="min-width:170px;font-family:Inter,sans-serif;">' +
          '<div style="font-size:10px;font-weight:700;color:#15803D;">' +
          escapeHtml(loc.location_id) +
          ' &bull; ' +
          escapeHtml(loc.location_type) +
          '</div>' +
          '<div style="font-size:13px;font-weight:700;color:#0F172A;margin:2px 0;">' +
          escapeHtml(loc.name) +
          '</div>' +
          '<div style="font-size:11px;color:#475569;">' +
          escapeHtml(loc.region) +
          '</div>' +
          '<div style="font-size:11px;font-family:monospace;color:#0F766E;margin-top:4px;">' +
          lat.toFixed(4) +
          ', ' +
          lng.toFixed(4) +
          '</div>' +
          (loc.detail_url
            ? '<div style="margin-top:6px;"><a href="' +
              escapeHtml(loc.detail_url) +
              '" style="font-size:11px;font-weight:600;color:#15803D;text-decoration:underline;">View Station &rarr;</a></div>'
            : '') +
          '</div>';

        marker.bindPopup(popupHtml);
      });

      if (coords.length > 1) {
        map.fitBounds(coords, { padding: [36, 36], maxZoom: 10 });
      } else if (coords.length === 1) {
        map.setView(coords[0], 7);
      }

      setTimeout(() => map.invalidateSize(), 120);
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    initLocationPickers();
    initOverviewMaps();
  });
})();
