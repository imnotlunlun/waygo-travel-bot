
// Initialize the map at Tamsui.
const map = L.map("map").setView(
    [25.1831017, 121.4108054],
    13
);

// Add OpenStreetMap tiles.
L.tileLayer(
    "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
    {
        attribution: "&copy; OpenStreetMap contributors",
        maxZoom: 19
    }
).addTo(map);

// Create separate panes for route outlines and route lines.
map.createPane("routeOutlinePane");
map.getPane("routeOutlinePane").style.zIndex = 410;

map.createPane("walkingRoutePane");
map.getPane("walkingRoutePane").style.zIndex = 420;

const params = new URLSearchParams(window.location.search);
const tripId = params.get("trip_id");
const token = params.get("token");

// Store route layers and full itinerary bounds.
const routeSegments = [];
const poiMarkers = [];
let itineraryBounds = [];
let segmentInfoCard = null;
let itinerarySummary = null;

const directionArrowLayer = L.layerGroup().addTo(map);

// Hide direction arrows in overview mode.
let activeSegmentIndex = null;

// Draw SVG direction arrows for the selected segment.
function drawDirectionArrows() {
    directionArrowLayer.clearLayers();

    if (activeSegmentIndex === null) {
        return;
    }

    const segment = routeSegments[activeSegmentIndex];

    if (!segment) {
        return;
    }

    const geometry = segment.geometry;
    const arrowSpacing = 70;
    let accumulatedDistance = 0;

    for (let i = 1; i < geometry.length; i++) {
        const start = map.latLngToLayerPoint(
            geometry[i - 1]
        );

        const end = map.latLngToLayerPoint(
            geometry[i]
        );

        const dx = end.x - start.x;
        const dy = end.y - start.y;
        const length = Math.hypot(dx, dy);

        if (length === 0) {
            continue;
        }

        const angle = Math.atan2(dy, dx)
            * 180 / Math.PI;

        let offset = arrowSpacing - accumulatedDistance;

        while (offset <= length) {
            const ratio = offset / length;

            const point = L.point(
                start.x + dx * ratio,
                start.y + dy * ratio
            );

            const position = map.layerPointToLatLng(point);

            const arrowIcon = L.divIcon({
                className: "",
                html: `
                    <svg
                        width="18"
                        height="18"
                        viewBox="0 0 18 18"
                        style="transform: rotate(${angle}deg)"
                    >
                        <path
                            d="M6 4 L11 9 L6 14"
                            fill="none"
                            stroke="white"
                            stroke-width="2.5"
                            stroke-linecap="round"
                            stroke-linejoin="round"
                        />
                    </svg>
                `,
                iconSize: [18, 18],
                iconAnchor: [9, 9]
            });

            L.marker(position, {
                icon: arrowIcon,
                interactive: false,
                keyboard: false,
                zIndexOffset: -1000
            }).addTo(directionArrowLayer);

            offset += arrowSpacing;
        }

        accumulatedDistance =
            (accumulatedDistance + length) % arrowSpacing;
    }
}

// Refresh arrows when the zoom level changes.
map.on("zoomend", drawDirectionArrows);

// Highlight the start and destination of the selected segment.
function updatePoiMarkers(index) {
    const segment = index === null
        ? null
        : routeSegments[index];

    poiMarkers.forEach(item => {
        const poi = item.poi;
        const marker = item.marker;

        // Restore the original marker in overview mode.
        if (!segment) {
            marker.setIcon(item.originalIcon);
            marker.setZIndexOffset(0);
            return;
        }

        const isActive =
            poi.stop_order === segment.from.stop_order ||
            poi.stop_order === segment.to.stop_order;

        const isStart = poi.stop_order === 0;
        const label = isStart ? "S" : poi.stop_order;

        const size = isActive ? 34 : 28;

        const color = isStart
            ? (isActive ? "#D64545" : "#B58A8A")
            : (isActive ? "#168A56" : "#78968A");

        const shadow = isActive
            ? (isStart
                ? "0 0 0 5px rgba(214,69,69,0.20)"
                : "0 0 0 5px rgba(22,138,86,0.20)")
            : "0 2px 5px rgba(0,0,0,0.20)";

        const icon = L.divIcon({
            className: "",
            html: `
                <div style="
                    background: ${color};
                    color: white;
                    width: ${size}px;
                    height: ${size}px;
                    box-sizing: border-box;
                    border-radius: 50%;
                    border: 2.5px solid white;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 13px;
                    font-weight: bold;
                    box-shadow: ${shadow};
                ">${label}</div>
            `,
            iconSize: [size, size],
            iconAnchor: [size / 2, size / 2]
        });

        marker.setIcon(icon);
        marker.setZIndexOffset(isActive ? 1000 : 0);
    });
}

// Switch between the full itinerary and a selected segment.
function selectRouteSegment(index) {
    if (index !== null && !routeSegments[index]) {
        return;
    }

    activeSegmentIndex = index;

    routeSegments.forEach((segment, segmentIndex) => {
        const isOverview = index === null;
        const isActive = segmentIndex === index;

        segment.line.setStyle({
            color: isOverview || isActive
                ? "#168A56"
                : "#78968A",
        weight: isActive ? 7 : 5,
        opacity: isOverview || isActive ? 1 : 0.85
});

    segment.outline.setStyle({
        weight: isActive ? 11 : 9,
        opacity: isOverview || isActive ? 1 : 0.8
});
    });

    if (index !== null) {
        const segment = routeSegments[index];

        // Keep the selected route above overlapping routes.
        segment.outline.bringToFront();
        segment.line.bringToFront();

        // Include both POI markers in the selected route bounds.
        const segmentBounds = segment.line.getBounds();

        segmentBounds.extend([
            segment.from.latitude,
            segment.from.longitude
        ]);

        segmentBounds.extend([
            segment.to.latitude,
            segment.to.longitude
        ]);

        map.fitBounds(segmentBounds, {
            paddingTopLeft: [45, 65],
            paddingBottomRight: [45, 190],
            maxZoom: 17
        });
    } else {
        // Restore the complete itinerary view.
        if (itineraryBounds.length > 0) {
            map.fitBounds(itineraryBounds, {
                padding: [40, 40],
                maxZoom: 15
            });
        }
    }

    drawDirectionArrows();
    updateSegmentInfoCard(index);
    updatePoiMarkers(index);
}

// Create a mobile-friendly route segment selector.
function createSegmentSelector() {
    const control = L.control({
        position: "topright"
    });

    control.onAdd = function () {
        const container = L.DomUtil.create("div");

        const select = L.DomUtil.create(
            "select",
            "",
            container
        );

        select.style.cssText = `
            background: white;
            color: #263238;
            border: 1px solid #DDE5DF;
            border-radius: 8px;
            padding: 10px;
            font-size: 14px;
            font-weight: 600;
            max-width: 180px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.15);
        `;

        select.setAttribute(
            "aria-label",
            "選擇步行路段"
        );

        // Add the full itinerary option.
        const overview = document.createElement("option");

        overview.value = "all";
        overview.textContent = "完整行程";

        select.appendChild(overview);

        // Add an option for each walking segment.
        routeSegments.forEach((segment, index) => {
            const option = document.createElement("option");

            const from = segment.from.stop_order === 0
                ? "S"
                : segment.from.stop_order;

            const to = segment.to.stop_order;

            option.value = String(index);
            option.textContent = `路段 ${from} → ${to}`;

            select.appendChild(option);
        });

        // Switch the displayed walking segment.
        select.addEventListener("change", () => {
            const index = select.value === "all"
                ? null
                : Number(select.value);

            selectRouteSegment(index);
        });

        // Prevent map interactions while using the selector.
        L.DomEvent.disableClickPropagation(container);
        L.DomEvent.disableScrollPropagation(container);

        return container;
    };

    control.addTo(map);
}

// Map stored POI categories to Chinese display labels.
const POI_CATEGORY_LABELS = {
    park: "公園",
    bubble_tea: "手搖飲",
    restaurant: "餐廳",
    cafe: "咖啡廳",
    department_store: "百貨公司",
    mall: "購物中心",
    museum: "博物館",
    gallery: "藝術展館",
    attraction: "觀光景點",
    monument: "歷史紀念地標",
    artwork: "公共藝術",
    viewpoint: "觀景平台",
    memorial: "歷史紀念物",
    marketplace: "傳統市場",
    garden: "花園",
    zoo: "動物園",
    theme_park: "主題樂園"
};

// Return a user-friendly POI category label.
function formatPoiCategory(category) {
    return Object.prototype.hasOwnProperty.call(
        POI_CATEGORY_LABELS,
        category
    )
        ? POI_CATEGORY_LABELS[category]
        : "未分類";
}

// Format estimated durations for display.
function formatDuration(minutes) {
    if (
        minutes == null ||
        !Number.isFinite(Number(minutes)) ||
        Number(minutes) < 0
    ) {
        return "尚未估算";
    }

    const total = Math.round(Number(minutes));
    const hours = Math.floor(total / 60);
    const remaining = total % 60;

    if (hours === 0) {
        return `${remaining} 分鐘`;
    }

    if (remaining === 0) {
        return `${hours} 小時`;
    }

    return `${hours} 小時 ${remaining} 分鐘`;
}

// Format walking distance in meters or kilometers.
function formatDistance(kilometers) {
    if (
        kilometers == null ||
        !Number.isFinite(Number(kilometers)) ||
        Number(kilometers) < 0
    ) {
        return "尚未估算";
    }

    const distance = Number(kilometers);

    if (distance < 1) {
        return `${Math.round(distance * 1000)} m`;
    }

    return `${distance.toFixed(2)} km`;
}

// Format opening hours for POI display.
function formatOpeningHours(openingHours) {
    if (
        typeof openingHours !== "string" ||
        openingHours.trim() === ""
    ) {
        return "營業時間未確認";
    }

    const value = openingHours.trim();

    if (value === "24/7") {
        return "24 小時開放";
    }

    return value;
}

// Build a popup for a POI or a specified starting location.
function createPoiPopup(poi) {
    const isStart = poi.stop_order === 0;

    const container = document.createElement("div");
    container.style.cssText = `
        min-width: 190px;
        max-width: 240px;
        color: #263238;
        padding: 4px 0;
    `;

    const label = document.createElement("div");
    label.style.cssText = `
        color: ${isStart ? "#D64545" : "#168A56"};
        font-size: 12px;
        font-weight: bold;
        margin-bottom: 6px;
    `;
    label.textContent = isStart
        ? "S · 行程起點"
        : `第 ${poi.stop_order} 站`;

    container.appendChild(label);

    const heading = document.createElement("div");
    heading.style.cssText = `
        font-size: 17px;
        font-weight: bold;
        line-height: 1.5;
        overflow-wrap: anywhere;
        margin-bottom: 10px;
    `;
    heading.textContent = poi.name;

    container.appendChild(heading);

    const details = document.createElement("div");
    details.style.cssText = `
        border-top: 1px solid #E5EBE7;
        padding-top: 10px;
    `;

    // Handle the specified starting location separately.
    if (isStart) {
        details.style.color = "#64776C";
        details.style.fontSize = "12px";
        details.textContent = "從此位置開始步行行程。";

        container.appendChild(details);
        return container;
    }

    // Identify the source of opening hours.
    const isEstimated = poi.opening_hours_source === "estimated";
    const isOsm = poi.opening_hours_source === "osm";

    const items = [
        {
            label: "景點類型",
            value: formatPoiCategory(poi.category)
        },
        {
            label: "預計停留",
            value: formatDuration(poi.visit_duration_minutes)
        },
        {
            label: isEstimated ? "參考營業時間" : "營業時間",
            value: formatOpeningHours(poi.opening_hours)
        },
        {
            label: "資料來源",
            value: isEstimated
                ? "系統推估"
                : isOsm
                    ? "OpenStreetMap"
                    : "尚未確認"
        }
    ];

    // Clearly warn users when opening hours are estimated.
    if (isEstimated) {
        items.push({
            label: "提醒",
            value: "請以分店公告為準"
        });
    }

    items.forEach(item => {
        const row = document.createElement("div");
        row.style.cssText = `
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            margin-bottom: 8px;
        `;

        const caption = document.createElement("span");
        caption.style.cssText = `
            font-size: 12px;
            color: #64776C;
        `;
        caption.textContent = item.label;

        const value = document.createElement("span");
        value.style.cssText = `
            font-size: 13px;
            font-weight: bold;
            color: #263238;
        `;
        value.textContent = item.value;

        row.appendChild(caption);
        row.appendChild(value);
        details.appendChild(row);
    });

    container.appendChild(details);

    return container;
}

// Create the walking segment information card.
function createSegmentInfoCard() {
    const control = L.control({
        position: "bottomleft"
    });

    control.onAdd = function () {
        segmentInfoCard = L.DomUtil.create("div");

        segmentInfoCard.style.cssText = `
            background: white;
            color: #263238;
            border: 1px solid #DDE5DF;
            border-radius: 12px;
            padding: 14px;
            width: 290px;
            max-width: calc(100vw - 48px);
            box-sizing: border-box;
            box-shadow: 0 3px 12px rgba(0,0,0,0.15);
            margin-bottom: 25px;
            display: none;
        `;

        L.DomEvent.disableClickPropagation(segmentInfoCard);
        L.DomEvent.disableScrollPropagation(segmentInfoCard);

        return segmentInfoCard;
    };

    control.addTo(map);
}

// Display the overall itinerary summary.
function showItinerarySummary() {
    if (!segmentInfoCard || !itinerarySummary) {
        return;
    }

    segmentInfoCard.replaceChildren();

    const data = itinerarySummary;

    const poiCount = data.ordered_locations.filter(
        poi => poi.stop_order !== 0
    ).length;

    // Display the summary header.
    const header = document.createElement("div");
    header.style.cssText = `
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
    `;

    const label = document.createElement("span");
    label.style.cssText = `
        color: #168A56;
        font-size: 13px;
        font-weight: bold;
    `;
    label.textContent = "完整行程總覽";

    const count = document.createElement("span");
    count.style.cssText = `
        color: #64776C;
        font-size: 12px;
    `;
    count.textContent = `${poiCount} 個景點`;

    header.appendChild(label);
    header.appendChild(count);
    segmentInfoCard.appendChild(header);

    // Display the estimated total trip duration.
    const totalLabel = document.createElement("div");
    totalLabel.style.cssText = `
        color: #64776C;
        font-size: 12px;
        margin-bottom: 4px;
    `;
    totalLabel.textContent = "預計旅遊時間";

    const totalValue = document.createElement("div");
    totalValue.style.cssText = `
        color: #168A56;
        font-size: 24px;
        font-weight: bold;
        margin-bottom: 12px;
    `;
    totalValue.textContent = formatDuration(
        data.total_trip_minutes
    );

    segmentInfoCard.appendChild(totalLabel);
    segmentInfoCard.appendChild(totalValue);

    // Display walking and visit details.
    const details = document.createElement("div");
    details.style.cssText = `
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 8px;
        border-top: 1px solid #E5EBE7;
        padding-top: 12px;
    `;

    const items = [
        {
            label: "步行距離",
            value: formatDistance(
                data.total_walking_distance_km
            )
        },
        {
            label: "步行時間",
            value: formatDuration(
                data.total_walking_minutes
            )
        },
        {
            label: "景點停留",
            value: formatDuration(
                data.total_visit_minutes
            )
        }
    ];

    items.forEach(item => {
        const column = document.createElement("div");

        const caption = document.createElement("div");
        caption.style.cssText = `
            font-size: 11px;
            color: #64776C;
            margin-bottom: 5px;
        `;
        caption.textContent = item.label;

        const value = document.createElement("div");
        value.style.cssText = `
            font-size: 14px;
            font-weight: bold;
            color: #263238;
            line-height: 1.5;
        `;
        value.textContent = item.value;

        column.appendChild(caption);
        column.appendChild(value);
        details.appendChild(column);
    });

    segmentInfoCard.appendChild(details);

    // Explain the estimation assumptions.
    const note = document.createElement("div");
    note.style.cssText = `
        font-size: 10px;
        color: #64776C;
        line-height: 1.5;
        margin-top: 12px;
    `;
    note.textContent =
        "步行時間以 3.5 km/h 估算，不含額外休息及排隊時間。";

    segmentInfoCard.appendChild(note);
    segmentInfoCard.style.display = "block";
}

// Update the information card for the selected segment.
function updateSegmentInfoCard(index) {
    if (!segmentInfoCard) {
        return;
    }

    segmentInfoCard.replaceChildren();

    if (index === null) {
        showItinerarySummary();
        return;
    }

    if (!routeSegments[index]) {
        segmentInfoCard.style.display = "none";
        return;
    }
    const segment = routeSegments[index];

    const from = segment.from;
    const to = segment.to;

    const fromOrder = from.stop_order === 0
        ? "S"
        : from.stop_order;

    // Display the selected segment number.
    const label = document.createElement("div");

    label.style.cssText = `
        color: #168A56;
        font-size: 12px;
        font-weight: bold;
        margin-bottom: 6px;
    `;

    label.textContent =
        `步行路段 ${fromOrder} → ${to.stop_order}`;

    segmentInfoCard.appendChild(label);

    // Display POI names safely as plain text.
    const heading = document.createElement("div");

    heading.style.cssText = `
        font-size: 16px;
        font-weight: bold;
        line-height: 1.5;
        overflow-wrap: anywhere;
        margin-bottom: 12px;
    `;

    heading.textContent = `${from.name} → ${to.name}`;

    segmentInfoCard.appendChild(heading);

    // Create a three-column information layout.
    const details = document.createElement("div");

    details.style.cssText = `
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 8px;
        border-top: 1px solid #E5EBE7;
        padding-top: 12px;
    `;

    const items = [
        {
            label: "步行時間",
            value: formatDuration(
                to.walking_minutes_from_previous
            )
        },
        {
            label: "步行距離",
            value: formatDistance(
                to.distance_from_previous_km
            )
        },
        {
            label: "下一站停留",
            value: formatDuration(
                to.visit_duration_minutes
            )
        }
    ];

    items.forEach(item => {
        const column = document.createElement("div");

        const caption = document.createElement("div");

        caption.style.cssText = `
            font-size: 11px;
            color: #789087;
            margin-bottom: 5px;
        `;

        caption.textContent = item.label;

        const value = document.createElement("div");

        value.style.cssText = `
            font-size: 14px;
            font-weight: bold;
            color: #263238;
        `;

        value.textContent = item.value;

        column.appendChild(caption);
        column.appendChild(value);

        details.appendChild(column);
    });

    segmentInfoCard.appendChild(details);

    // Explain the walking time estimation method.
    const note = document.createElement("div");

    note.style.cssText = `
        font-size: 10px;
        color: #789087;
        margin-top: 12px;
    `;

    note.textContent = "步行時間以 3.5 km/h 估算";

    segmentInfoCard.appendChild(note);

    segmentInfoCard.style.display = "block";
}

// Load the saved optimized itinerary.
fetch(`/api/trips/${encodeURIComponent(tripId)}/itinerary?token=${encodeURIComponent(token)}`)
    .then(response => {
        if (!response.ok) {
            throw new Error("Failed to load optimized itinerary");
        }

        return response.json();
    })
    .then(data => {
        itinerarySummary = data;
        const bounds = [];
        const locations = data.ordered_locations;

        // Display compact numbered POI markers.
        locations.forEach(poi => {
            const isStart = poi.stop_order === 0;
            const markerLabel = isStart ? "S" : poi.stop_order;
            const markerColor = isStart ? "#D64545" : "#168A56";

            const markerIcon = L.divIcon({
                className: "",
                html: `
                    <div style="
                        background: ${markerColor};
                        color: white;
                        width: 28px;
                        height: 28px;
                        box-sizing: border-box;
                        border-radius: 50%;
                        border: 2.5px solid white;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        font-size: 13px;
                        font-weight: bold;
                        box-shadow: 0 2px 5px rgba(0,0,0,0.25);
                    ">${markerLabel}</div>
                `,
                iconSize: [28, 28],
                iconAnchor: [14, 14]
            });

            const position = [
                poi.latitude,
                poi.longitude
            ];

            const marker = L.marker(position, {
                icon: markerIcon
            }).addTo(map);

            marker.bindPopup(createPoiPopup(poi), {
                maxWidth: 280,
                minWidth: 190
        });

            // Store POI markers for segment highlighting.
            poiMarkers.push({
                poi: poi,
                marker: marker,
                originalIcon: markerIcon
            });

            bounds.push(position);
        });

        // Draw actual walking routes with white outlines.
        locations.forEach((poi, index) => {
            const geometry = poi.route_geometry;

            if (
                index === 0 ||
                !Array.isArray(geometry) ||
                geometry.length < 2
            ) {
                return;
            }

            // Draw the white route outline.
            const outline = L.polyline(geometry, {
                pane: "routeOutlinePane",
                color: "#FFFFFF",
                weight: 9,
                opacity: 1,
                lineCap: "round",
                lineJoin: "round",
                interactive: false
            }).addTo(map);

            // Draw the main green walking route.
            const routeLine = L.polyline(geometry, {
                pane: "walkingRoutePane",
                color: "#168A56",
                weight: 5,
                opacity: 1,
                lineCap: "round",
                lineJoin: "round"
            }).addTo(map);

            // Store route data for segment selection.
            routeSegments.push({
                from: locations[index - 1],
                to: poi,
                geometry: geometry,
                outline: outline,
                line: routeLine
            });

            geometry.forEach(position => {
                bounds.push(position);
            });
        });

        // Save the full itinerary bounds.
        itineraryBounds = bounds;

        // Fit all POIs and walking routes.
        if (bounds.length > 0) {
            map.fitBounds(bounds, {
                padding: [40, 40],
                maxZoom: 15
            });
        }

        // Enable route segment selection and information card.
        createSegmentSelector();
        createSegmentInfoCard();
        showItinerarySummary();
        drawDirectionArrows();

        console.log(
            "WAYGO optimized POIs loaded:",
            locations.length
        );

        console.log(
            "WAYGO walking route segments loaded:",
            routeSegments.length
        );
    })
    .catch(error => {
        console.error("WAYGO map error:", error);
    });
