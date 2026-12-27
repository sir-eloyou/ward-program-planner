import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';
import 'model.dart';
class PlannerStore {
  static const key='ward_planner_programs_v1';
  final SharedPreferencesAsync _prefs;
  PlannerStore({SharedPreferencesAsync? prefs}): _prefs=prefs??SharedPreferencesAsync();
  Future<List<Program>> load() async {
    final raw=await _prefs.getString(key);
    if(raw==null) return [];
    final decoded=jsonDecode(raw) as List<dynamic>;
    return decoded.map((value)=>Program.fromJson(Map<String,dynamic>.from(value as Map))).toList();
  }
  Future<void> save(List<Program> programs) => _prefs.setString(key,jsonEncode(programs.map((p)=>p.toJson()).toList()));
}
