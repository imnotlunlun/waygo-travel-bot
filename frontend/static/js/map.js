// Initialize the map at Tamsui.
        const map = L.map("map").setView([25.1831017, 121.4108054], 13);

        // Add OpenStreetMap tiles.
        L.tileLayer(
            "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
            {
                attribution: "&copy; OpenStreetMap contributors",
                maxZoom: 19
            }
        ).addTo(map);

        const params = new URLSearchParams(window.location.search);
        const tripId = params.get("trip_id");
        const token = params.get("token");

        // Load the saved optimized itinerary from the WAYGO API.
        fetch(`/api/trips/${encodeURIComponent(tripId)}/itinerary?token=${encodeURIComponent(token)}`)
            .then(response => {
                if (!response.ok) {
                    throw new Error("Failed to load optimized itinerary");
                }

                return response.json();
            })
            .then(data => {
                const bounds = [];

                // Display locations in optimized visit order.
                data.ordered_locations.forEach((poi) => {
                    // Distinguish the external start from regular POIs.
                    const isStart = poi.stop_order === 0;
                    const markerLabel = isStart ? "S" : poi.stop_order;
                    const markerColor = isStart ? "#168A56" : "#E53935";

                    // Create a marker based on the location type.
                    const markerIcon = L.divIcon({
                        className: "",
                        html: `
                            <div style="
                                background: ${markerColor};
                                color: white;
                                width: 34px;
                                height: 34px;
                                border-radius: 50%;
                                border: 3px solid white;
                                display: flex;
                                align-items: center;
                                justify-content: center;
                                font-size: 16px;
                                font-weight: bold;
                                box-shadow: 0 2px 8px rgba(0,0,0,0.35);
                            ">${markerLabel}</div>
                        `,
                        iconSize: [40, 40],
                        iconAnchor: [20, 20]
                    });

                    const position = [
                        poi.latitude,
                        poi.longitude
                    ];

                    // Add the POI marker to the map.
                    const marker = L.marker(position, {
                        icon: markerIcon
                    }).addTo(map);

                    // Display the POI name safely.
                    marker.bindPopup(
                        document.createTextNode(poi.name)
                    );

                    bounds.push(position);
                });


                // Connect POIs in optimized order (visual guide only).
                if (bounds.length > 1) {
                    L.polyline(bounds, {
                        color: "#E53935",
                        weight: 4,
                        opacity: 0.8,
                        dashArray: "8, 8"
                    }).addTo(map);
                }


                // Adjust the map to show all POIs.
                if (bounds.length > 0) {
                    map.fitBounds(bounds, {
                        padding: [40, 40],
                        maxZoom: 15
                    });
                }

                console.log(
                    "WAYGO optimized POIs loaded:",
                    data.ordered_locations.length
                );
            })
            .catch(error => {
                console.error("WAYGO map error:", error);
            });