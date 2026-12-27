import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

import 'model.dart';

abstract interface class ProgramStore {
  Future<List<Program>> load();
  Future<void> save(List<Program> programs);
}

class PlannerStore implements ProgramStore {
  static const key = 'ward_planner_programs_v1';
  SharedPreferencesAsync? _prefs;
  SharedPreferencesAsync get _storage => _prefs ??= SharedPreferencesAsync();
  PlannerStore({SharedPreferencesAsync? prefs}) : _prefs = prefs;
  @override
  Future<List<Program>> load() async {
    final raw = await _storage.getString(key);
    if (raw == null) return [];
    final decoded = jsonDecode(raw) as List<dynamic>;
    return decoded
        .map(
          (value) => Program.fromJson(Map<String, dynamic>.from(value as Map)),
        )
        .toList();
  }

  @override
  Future<void> save(List<Program> programs) => _storage.setString(
    key,
    jsonEncode(programs.map((p) => p.toJson()).toList()),
  );
}
