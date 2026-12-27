import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_svg/flutter_svg.dart';
import 'package:intl/intl.dart';
import 'package:url_launcher/url_launcher.dart';
import 'model.dart';
import 'store.dart';
const navy=Color(0xff153650), ink=Color(0xff173651), gold=Color(0xffe9c588), paper=Color(0xfff7f9fa), border=Color(0xffc5d2da);
const unofficialAdvisory = 'This is an independent, unofficial planning tool. It is not affiliated with, endorsed by, or an official app of The Church of Jesus Christ of Latter-day Saints.';
const creatorCredit = 'Vibecoded by Angelo Caringal';
const supportContact = 'For issues, problems, or suggestions, please email angelobcaringal@gmail.com';
const githubRepository = 'https://github.com/sir-eloyou/ward-program-planner';
void main()=>runApp(const WardPlannerApp());
class PlannerFooter extends StatelessWidget {
  const PlannerFooter({super.key});
  Future<void> _openExternal(BuildContext context, Uri uri) async {
    try {
      if (await launchUrl(uri, mode: LaunchMode.externalApplication)) return;
    } catch (_) {
      // A device might not have a compatible email app or browser.
    }
    if (context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(
        content: Text('Could not open ${uri.scheme == 'mailto' ? 'email app' : 'browser'}.')));
    }
  }
  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 22, horizontal: 12),
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const Divider(color: border),
        const SizedBox(height: 12),
        const Text(creatorCredit, textAlign: TextAlign.center,
          style: TextStyle(fontWeight: FontWeight.w600, fontSize: 13)),
        const SizedBox(height: 6),
        TextButton(
          onPressed: () => _openExternal(context,
            Uri(scheme: 'mailto', path: 'angelobcaringal@gmail.com')),
          child: const Text(supportContact, textAlign: TextAlign.center,
            style: TextStyle(fontSize: 13)),
        ),
        TextButton.icon(
          onPressed: () => _openExternal(context, Uri.parse(githubRepository)),
          icon: const Icon(Icons.code, size: 16),
          label: const Text('GitHub repository', textAlign: TextAlign.center),
        ),
        const SelectableText(githubRepository, textAlign: TextAlign.center,
          style: TextStyle(fontSize: 12)),
      ],
    ),
  );
}
class WardPlannerApp extends StatelessWidget {
  const WardPlannerApp({super.key, this.store});
  final ProgramStore? store;
  @override Widget build(BuildContext context)=>MaterialApp(
    title:'Ward Program Planner', debugShowCheckedModeBanner:false,
    theme:ThemeData(useMaterial3:true, colorScheme:ColorScheme.fromSeed(seedColor:navy,primary:navy,surface:Colors.white,onSurface:ink), scaffoldBackgroundColor:paper,
      appBarTheme:const AppBarTheme(backgroundColor:navy,foregroundColor:Colors.white, elevation:0),
      textTheme:const TextTheme(headlineMedium:TextStyle(fontSize:26,color:ink,fontFamily:'serif'),titleLarge:TextStyle(fontSize:20,color:ink,fontFamily:'serif')),
      cardTheme:CardThemeData(color:Colors.white, elevation:0, shape:RoundedRectangleBorder(borderRadius:BorderRadius.circular(12),side:const BorderSide(color:border))),
      inputDecorationTheme:InputDecorationTheme(border:OutlineInputBorder(borderRadius:BorderRadius.circular(8)),enabledBorder:OutlineInputBorder(borderSide:const BorderSide(color:border),borderRadius:BorderRadius.circular(8))),
      ), home:PlannerHome(store:store??PlannerStore()));
}
class PlannerHome extends StatefulWidget {
  const PlannerHome({super.key,required this.store});final ProgramStore store;
  @override State<PlannerHome> createState()=>_PlannerHomeState();
}
class _PlannerHomeState extends State<PlannerHome>{
  List<Program> programs=[];bool loading=true;String? loadError;int tab=0;
  @override void initState(){
    super.initState();
    load();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      showDialog<void>(
        context: context,
        barrierDismissible: false,
        builder: (dialogContext) => PopScope(
          canPop: false,
          child: AlertDialog(
            scrollable: true,
            title: const Text('Independent app notice'),
            content: const Text(unofficialAdvisory),
            actions: [
              FilledButton(
                onPressed: () => Navigator.of(dialogContext).pop(),
                child: const Text('Acknowledge'),
              ),
            ],
          ),
        ),
      );
    });
  }
  Future<void> load() async {
    try { final values=await widget.store.load(); if(mounted)setState((){programs=values;loading=false;});}
    catch(_){if(mounted)setState(() {loadError='Saved programs could not be read. No records were changed.';loading=false;});}
  }
  Future<void> save(List<Program> next) async {
    try {await widget.store.save(next);if(mounted)setState(()=>programs=next);}
    catch(_){if(mounted)ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content:Text('Unable to save. Please try again.')));}
  }
  Future<void> edit({Program? program,String? type})async{
    final updated=await Navigator.of(context).push<Program>(MaterialPageRoute(builder:(_)=>ProgramEditor(program:program,type:type??types.first)));
    if(updated!=null){await save([for(final p in programs)if(p.id!=updated.id)p,updated]);if(mounted)setState(()=>tab=1);}
  }
  Future<void> remove(Program program)async{
    final yes=await showDialog<bool>(context:context,builder:(c)=>AlertDialog(title:const Text('Delete program?'),content:Text('Remove "${program.title}" and its saved attendance?'),actions:[TextButton(onPressed:()=>Navigator.pop(c,false),child:const Text('Cancel')),FilledButton(onPressed:()=>Navigator.pop(c,true),child:const Text('Delete'))]));
    if(yes==true) await save(programs.where((p)=>p.id!=program.id).toList());
  }
  @override Widget build(BuildContext context){
    final sorted=[...programs]..sort((a,b)=>b.date.compareTo(a.date));final stats=AttendanceSummary.fromPrograms(programs);
    return Scaffold(appBar:AppBar(title:Row(children:[Image.asset('assets/church-symbol.png',height:38,width:26,fit:BoxFit.contain),const SizedBox(width:10),const Expanded(child:Text('Ward Program Planner',style:TextStyle(fontFamily:'serif',fontSize:19),overflow:TextOverflow.ellipsis))])),
      body:loading?const Center(child:CircularProgressIndicator()):loadError!=null?Center(child:Padding(padding:const EdgeInsets.all(20),child:Text(loadError!))):SafeArea(child:LayoutBuilder(builder:(context, c)=>Center(child:ConstrainedBox(constraints:const BoxConstraints(maxWidth:960),child:ListView(padding:const EdgeInsets.all(16),children:[
        if(tab==0)...[
          Container(padding:const EdgeInsets.all(22),decoration:BoxDecoration(color:const Color(0xfffef5e6),borderRadius:BorderRadius.circular(18),image:const DecorationImage(image:AssetImage('assets/valley.webp'),fit:BoxFit.cover,alignment:Alignment.centerRight,colorFilter:ColorFilter.mode(Color(0x88fff6e7),BlendMode.screen))),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[Text(DateFormat('EEEE, MMMM d, y').format(DateTime.now()).toUpperCase(),style:const TextStyle(color:Color(0xff896523),fontWeight:FontWeight.bold,letterSpacing:1)),const SizedBox(height:10),Text('Ward Program Planner',style:Theme.of(context).textTheme.headlineMedium),const SizedBox(height:5),const Text('Prepare and conduct your meetings and activities.'),const SizedBox(height:12),FilledButton.icon(onPressed:()=>setState(()=>tab=2),icon:const Icon(Icons.add),label:const Text('New program'))])),const SizedBox(height:18),
          const Text('Quick start',style:TextStyle(fontFamily:'serif',fontSize:22)),
          Wrap(spacing:10,runSpacing:10,children:[for(final t in types.take(5)) SizedBox(width:c.maxWidth<600?(c.maxWidth-44)/2:190,child:Card(child:InkWell(borderRadius:BorderRadius.circular(12),onTap:()=>edit(type:t),child:Padding(padding:const EdgeInsets.all(14),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[Icon(t==types.first?Icons.church_outlined:Icons.event_note_outlined,color:navy),const SizedBox(height:8),Text(t,style:const TextStyle(fontWeight:FontWeight.w600)),const SizedBox(height:4),const Text('Create program',style:TextStyle(fontSize:13))])))))]),
          const SizedBox(height:20),_attendance(stats),
          const SizedBox(height:20),const Text('Recent programs',style:TextStyle(fontFamily:'serif',fontSize:22)),
          if(sorted.isEmpty)const Card(child:Padding(padding:EdgeInsets.all(18),child:Text('No programs yet. Choose a quick start to create one.'))),
          for(final p in sorted.take(3))_entry(p),
        ] else if(tab==1)...[
          Row(children:[Expanded(child:Text('Programs',style:Theme.of(context).textTheme.headlineMedium)),FilledButton.icon(onPressed:()=>edit(),icon:const Icon(Icons.add),label:const Text('New'))]),
          _attendance(stats),
          if(sorted.isEmpty)const Card(child:Padding(padding:EdgeInsets.all(20),child:Text('No programs yet.'))),
          for(final p in sorted)_entry(p),
        ] else if(tab==2)...[
          Text('Templates',style:Theme.of(context).textTheme.headlineMedium),const Text('Choose a program to get started.'),for(final t in types) Card(child:ListTile(leading:const Icon(Icons.description_outlined),title:Text(t),trailing:const Icon(Icons.chevron_right),onTap:()=>edit(type:t))),
        ] else ...[
          Text('Settings',style:Theme.of(context).textTheme.headlineMedium),const Card(child:ListTile(title:Text('Storage'),subtitle:Text('Programs and attendance are stored locally on this Android device.'),leading:Icon(Icons.cloud_off))),
          const Card(child:ListTile(title:Text('Privacy'),subtitle:Text('Attendance records only a total, not individual names. No account or network requests are needed.'),leading:Icon(Icons.privacy_tip_outlined))),
          Card(child:ListTile(title:const Text('About Ward Program Planner'),subtitle:const Text('Native Flutter Android preview · v0.1.0'),leading:SvgPicture.asset('assets/icon.svg',width:36,height:36))),
        ],
        const PlannerFooter(),
      ]))))),
      bottomNavigationBar:NavigationBar(backgroundColor:Colors.white,indicatorColor:const Color(0xffe3ebef),selectedIndex:tab,onDestinationSelected:loadError!=null?null:(value)=>setState(()=>tab=value),destinations:const [NavigationDestination(icon:Icon(Icons.dashboard_outlined),label:'Dashboard'),NavigationDestination(icon:Icon(Icons.folder_copy_outlined),label:'Programs'),NavigationDestination(icon:Icon(Icons.dashboard_customize_outlined),label:'Templates'),NavigationDestination(icon:Icon(Icons.settings_outlined),label:'Settings')]));
  }
  Widget _attendance(AttendanceSummary stats)=>Card(child:Padding(padding:const EdgeInsets.all(16),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[const Row(children:[Icon(Icons.people_outline),SizedBox(width:8),Text('Attendance',style:TextStyle(fontWeight:FontWeight.w700,fontFamily:'serif',fontSize:20))]),const SizedBox(height:12),Wrap(spacing:24,runSpacing:12,children:[_metric('${stats.total}','Recorded attendees'),_metric('${stats.recorded}','Programs recorded'),_metric('${stats.unrecorded}','Not recorded')]),const SizedBox(height:8),const Text('Attendance totals count visits across programs, not unique people.',style:TextStyle(fontSize:12))])));
  Widget _metric(String value,String label)=>Column(crossAxisAlignment:CrossAxisAlignment.start,children:[Text(value,style:const TextStyle(fontSize:24,fontWeight:FontWeight.bold)),Text(label,style:const TextStyle(fontSize:12))]);
  Widget _entry(Program p)=>Card(child:Padding(padding:const EdgeInsets.all(14),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[Text(p.title,style:const TextStyle(fontWeight:FontWeight.bold,fontSize:20,fontFamily:'serif')),Text('${p.type} · ${DateFormat('EEEE, MMM d, y').format(p.date)} · ${p.time}'),if(p.location.isNotEmpty)Text(p.location),const SizedBox(height:8),Row(children:[const Icon(Icons.people_outline,size:18),const SizedBox(width:6),Expanded(child:Text(p.attendance==null?'Attendance not recorded':'${p.attendance} attended'))]),const SizedBox(height:6),Wrap(spacing:8,children:[OutlinedButton.icon(onPressed:()=>edit(program:p),icon:const Icon(Icons.edit_outlined),label:const Text('Edit')),OutlinedButton.icon(onPressed:()=>Navigator.push(context,MaterialPageRoute(builder:(_)=>ProgramPreview(program:p))),icon:const Icon(Icons.description_outlined),label:const Text('Agenda')),IconButton(tooltip:'Delete program',onPressed:()=>remove(p),icon:const Icon(Icons.delete_outline))])])));
}
class ProgramEditor extends StatefulWidget{
  const ProgramEditor({super.key,this.program,required this.type});final Program? program;final String type;
  @override State<ProgramEditor> createState()=>_ProgramEditorState();
}
class _ProgramEditorState extends State<ProgramEditor>{
  final form=GlobalKey<FormState>();late final TextEditingController title,location,attendance;late String type;late DateTime date;late TimeOfDay time;late List<ProgramItem> items;
  @override void initState(){super.initState();final p=widget.program;type=p?.type??widget.type;title=TextEditingController(text:p?.title??type);location=TextEditingController(text:p?.location??'');attendance=TextEditingController(text:p?.attendance?.toString()??'');date=p?.date??DateTime.now();final parts=(p?.time??'09:00').split(':');time=TimeOfDay(hour:int.parse(parts[0]),minute:int.parse(parts[1]));items=[...(p?.items??defaultItems(type))];}
  @override void dispose(){title.dispose();location.dispose();attendance.dispose();super.dispose();}
  Future<void> changeItem({int? index}) async {
    final heading=TextEditingController(text:index==null?'':items[index].heading),detail=TextEditingController(text:index==null?'':items[index].detail);
    final result=await showDialog<ProgramItem>(context:context,builder:(c)=>AlertDialog(title:Text(index==null?'Add program item':'Edit program item'),content:Column(mainAxisSize:MainAxisSize.min,children:[TextField(controller:heading,decoration:const InputDecoration(labelText:'Item title')),const SizedBox(height:12),TextField(controller:detail,decoration:const InputDecoration(labelText:'Name or details'))]),actions:[TextButton(onPressed:()=>Navigator.pop(c),child:const Text('Cancel')),FilledButton(onPressed:()=>heading.text.trim().isEmpty?null:Navigator.pop(c,ProgramItem(heading.text.trim(),detail.text.trim())),child:const Text('Save'))]));
    heading.dispose();detail.dispose();if(result!=null&&mounted)setState((){if(index==null){items.add(result);}else{items[index]=result;}});
  }
  void submit(){if(!form.currentState!.validate())return;Navigator.pop(context,Program(id:widget.program?.id??DateTime.now().microsecondsSinceEpoch.toString(),title:title.text.trim(),type:type,date:date,time:'${time.hour.toString().padLeft(2,'0')}:${time.minute.toString().padLeft(2,'0')}',location:location.text.trim(),attendance:attendance.text.isEmpty?null:int.parse(attendance.text),items:items));}
  @override Widget build(BuildContext context)=>Scaffold(appBar:AppBar(title:const Text('Program Editor'),actions:[TextButton(onPressed:submit,child:const Text('Save',style:TextStyle(color:Colors.white)))]),body:SafeArea(child:Center(child:ConstrainedBox(constraints:const BoxConstraints(maxWidth:760),child:Form(key:form,child:ListView(padding:const EdgeInsets.all(16),children:[
    Text('Program details',style:Theme.of(context).textTheme.titleLarge),const SizedBox(height:12),
    TextFormField(controller:title,decoration:const InputDecoration(labelText:'Program title'),validator:(v)=>v==null||v.trim().isEmpty?'Enter a title':null),const SizedBox(height:12),
    DropdownButtonFormField<String>(initialValue:type,decoration:const InputDecoration(labelText:'Program type'),items:types.map((v)=>DropdownMenuItem(value:v,child:Text(v))).toList(),onChanged:(v){if(v!=null)setState(()=>type=v);}),
    const SizedBox(height:12),Wrap(spacing:8,runSpacing:8,children:[OutlinedButton.icon(onPressed:()async{final d=await showDatePicker(context:context,initialDate:date,firstDate:DateTime(2000),lastDate:DateTime(2100));if(d!=null&&mounted)setState(()=>date=d);},icon:const Icon(Icons.calendar_today),label:Text(DateFormat.yMMMd().format(date))),OutlinedButton.icon(onPressed:()async{final t=await showTimePicker(context:context,initialTime:time);if(t!=null&&mounted)setState(()=>time=t);},icon:const Icon(Icons.schedule),label:Text(time.format(context)))]),
    const SizedBox(height:12),TextFormField(controller:location,decoration:const InputDecoration(labelText:'Location')),const SizedBox(height:16),
    Card(child:Padding(padding:const EdgeInsets.all(14),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[const Row(children:[Icon(Icons.people_outline),SizedBox(width:8),Text('Attendance',style:TextStyle(fontSize:20,fontFamily:'serif',fontWeight:FontWeight.w600))]),const SizedBox(height:8),const Text('Enter the total number of people who attended. Leave blank if not yet recorded.'),const SizedBox(height:12),TextFormField(controller:attendance,keyboardType:TextInputType.number,inputFormatters:[FilteringTextInputFormatter.digitsOnly,LengthLimitingTextInputFormatter(6)],decoration:const InputDecoration(labelText:'Number attended',hintText:'e.g. 10'),validator:(v)=>v==null||v.isEmpty||(int.tryParse(v)!=null&&Program.validAttendance(int.tryParse(v)))?null:'Enter 0–999999'),if(attendance.text.isNotEmpty)TextButton(onPressed:()=>setState(()=>attendance.clear()),child:const Text('Clear attendance'))]))),
    const SizedBox(height:16),Row(children:[Expanded(child:Text('Program items',style:Theme.of(context).textTheme.titleLarge)),TextButton.icon(onPressed:()=>changeItem(),icon:const Icon(Icons.add),label:const Text('Add item'))]),
    for(var i=0;i<items.length;i++)Card(child:ListTile(title:Text(items[i].heading),subtitle:items[i].detail.isEmpty?null:Text(items[i].detail),onTap:()=>changeItem(index:i),trailing:IconButton(tooltip:'Remove item',icon:const Icon(Icons.delete_outline),onPressed:()=>setState(()=>items.removeAt(i))))),
    const SizedBox(height:12),FilledButton.icon(onPressed:submit,icon:const Icon(Icons.check),label:const Text('Save program')),const PlannerFooter()
  ]))))));
}
class ProgramPreview extends StatelessWidget{
  const ProgramPreview({super.key,required this.program});final Program program;
  @override Widget build(BuildContext context)=>Scaffold(appBar:AppBar(title:const Text('Agenda')),body:SafeArea(child:Center(child:ConstrainedBox(constraints:const BoxConstraints(maxWidth:720),child:ListView(padding:const EdgeInsets.all(16),children:[Card(child:Container(padding:const EdgeInsets.all(22),decoration:BoxDecoration(border:Border.all(color:gold,width:2),borderRadius:BorderRadius.circular(12)),child:Column(children:[SvgPicture.asset('assets/icon.svg',width:48,height:48),const SizedBox(height:12),Text(program.title,textAlign:TextAlign.center,style:Theme.of(context).textTheme.headlineMedium),Text(DateFormat.yMMMMd().format(program.date)),Text(program.time),if(program.location.isNotEmpty)Text(program.location),const Divider(color:gold),for(final item in program.items)Padding(padding:const EdgeInsets.symmetric(vertical:6),child:Row(crossAxisAlignment:CrossAxisAlignment.start,children:[Expanded(child:Text(item.heading,style:const TextStyle(fontWeight:FontWeight.w600))),if(item.detail.isNotEmpty)Expanded(child:Text(item.detail,textAlign:TextAlign.end))]))]))),const PlannerFooter()])))));
}
