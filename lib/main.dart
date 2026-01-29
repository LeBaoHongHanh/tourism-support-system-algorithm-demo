import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:google_maps_flutter/google_maps_flutter.dart';

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return const MaterialApp(
      debugShowCheckedModeBanner: false,
      home: MapScreen(),
    );
  }
}

class Place {
  final String id;
  final String name;
  final double lat;
  final double lng;
  final bool visited;
  final String description;

  Place({
    required this.id,
    required this.name,
    required this.lat,
    required this.lng,
    required this.visited,
    required this.description,
  });

  factory Place.fromJson(Map<String, dynamic> json) {
    return Place(
      id: json['id'],
      name: json['name'],
      lat: json['lat'],
      lng: json['lng'],
      visited: json['visited'],
      description: json['description'],
    );
  }
}

class MapScreen extends StatefulWidget {
  const MapScreen({super.key});

  @override
  State<MapScreen> createState() => _MapScreenState();
}

class _MapScreenState extends State<MapScreen> {
  GoogleMapController? _mapController;

  List<Place> places = [];
  Set<Marker> markers = {};

  int selectedIndex = -1;

  final String fakeApiResponse = '''
[
  {
    "id": "1",
    "name": "Ben Thanh Market",
    "lat": 10.7720,
    "lng": 106.6983,
    "visited": true,
    "description": "Famous traditional market"
  },
  {
    "id": "2",
    "name": "Notre Dame Cathedral",
    "lat": 10.7798,
    "lng": 106.6990,
    "visited": false,
    "description": "French architecture building"
  },
  {
    "id": "3",
    "name": "Landmark 81",
    "lat": 10.7942,
    "lng": 106.7217,
    "visited": false,
    "description": "Tallest building in Vietnam"
  }
]
''';

  @override
  void initState() {
    super.initState();
    loadData();
  }

  void loadData() {
    final List decoded = jsonDecode(fakeApiResponse);
    places = decoded.map((e) => Place.fromJson(e)).toList();
    createMarkers();
  }

  void createMarkers() {
    markers.clear();

    for (int i = 0; i < places.length; i++) {
      final place = places[i];

      markers.add(
        Marker(
          markerId: MarkerId(place.id),
          position: LatLng(place.lat, place.lng),
          icon: BitmapDescriptor.defaultMarkerWithHue(
            place.visited
                ? BitmapDescriptor.hueGreen
                : BitmapDescriptor.hueRed,
          ),
          infoWindow: InfoWindow(
            title: place.name,
            snippet: place.description,
          ),
          onTap: () {
            setState(() {
              selectedIndex = i;
            });
          },
        ),
      );
    }

    setState(() {});
  }

  void fitCameraToBounds() {
    if (_mapController == null || places.isEmpty) return;

    double minLat = places.first.lat;
    double maxLat = places.first.lat;
    double minLng = places.first.lng;
    double maxLng = places.first.lng;

    for (var p in places) {
      minLat = p.lat < minLat ? p.lat : minLat;
      maxLat = p.lat > maxLat ? p.lat : maxLat;
      minLng = p.lng < minLng ? p.lng : minLng;
      maxLng = p.lng > maxLng ? p.lng : maxLng;
    }

    LatLngBounds bounds = LatLngBounds(
      southwest: LatLng(minLat, minLng),
      northeast: LatLng(maxLat, maxLng),
    );

    _mapController!.animateCamera(
      CameraUpdate.newLatLngBounds(bounds, 80),
    );
  }

  void moveToPlace(Place place) {
    _mapController?.animateCamera(
      CameraUpdate.newLatLngZoom(
        LatLng(place.lat, place.lng),
        15,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text("Travel History Map"),
        actions: [
          IconButton(
            icon: const Icon(Icons.center_focus_strong),
            onPressed: fitCameraToBounds,
          )
        ],
      ),
      body: Column(
        children: [
          Expanded(
            flex: 2,
            child: GoogleMap(
              initialCameraPosition: const CameraPosition(
                target: LatLng(10.7720, 106.6983),
                zoom: 12,
              ),
              markers: markers,
              onMapCreated: (controller) {
                _mapController = controller;
                fitCameraToBounds();
              },
            ),
          ),
          Expanded(
            child: ListView.builder(
              itemCount: places.length,
              itemBuilder: (context, index) {
                final place = places[index];

                return ListTile(
                  selected: selectedIndex == index,
                  title: Text(place.name),
                  subtitle: Text(
                    place.visited ? "Visited" : "Not visited",
                    style: TextStyle(
                      color: place.visited ? Colors.green : Colors.red,
                    ),
                  ),
                  onTap: () {
                    setState(() {
                      selectedIndex = index;
                    });
                    moveToPlace(place);
                  },
                );
              },
            ),
          ),
        ],
      ),
    );
  }
}
