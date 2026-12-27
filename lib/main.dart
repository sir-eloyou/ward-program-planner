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
    theme:ThemeData(useMaterial3:true, colorScheme:ColorScheme.fromSeed(seedColor:navy,primary:const Color(0xff195176),surface:Colors.white,onSurface:ink),fontFamily:'Source Sans 3', scaffoldBackgroundColor:paper,
      appBarTheme:const AppBarTheme(backgroundColor:navy,foregroundColor:Colors.white, elevation:0),
      textTheme:const TextTheme(headlineMedium:TextStyle(fontSize:26,color:ink,fontFamily:'Lora'),titleLarge:TextStyle(fontSize:20,color:ink,fontFamily:'Lora')),
      cardTheme:CardThemeData(color:Colors.white, elevation:0, shape:RoundedRectangleBorder(borderRadius:BorderRadius.circular(12),side:const BorderSide(color:border))),
      filledButtonTheme:FilledButtonThemeData(style:FilledButton.styleFrom(backgroundColor:const Color(0xff195176),foregroundColor:Colors.white,shape:RoundedRectangleBorder(borderRadius:BorderRadius.circular(8)),minimumSize:const Size(48,44),padding:const EdgeInsets.symmetric(horizontal:14,vertical:10))),
      outlinedButtonTheme:OutlinedButtonThemeData(style:OutlinedButton.styleFrom(foregroundColor:ink,backgroundColor:Colors.white,side:const BorderSide(color:border),shape:RoundedRectangleBorder(borderRadius:BorderRadius.circular(8)),minimumSize:const Size(44,42))),
      inputDecorationTheme:InputDecorationTheme(border:OutlineInputBorder(borderRadius:BorderRadius.circular(8)),enabledBorder:OutlineInputBorder(borderSide:const BorderSide(color:border),borderRadius:BorderRadius.circular(8))),
      ), home:PlannerHome(store:store??PlannerStore()));
}
class PlannerHome extends StatefulWidget {
  const PlannerHome({super.key, required this.store});
  final ProgramStore store;
  @override State<PlannerHome> createState() => _PlannerHomeState();
}
class _PlannerHomeState extends State<PlannerHome> {
  List<Program> programs = [];
  bool loading = true;
  String? loadError;
  int tab = 0, listTab = 0;
  DateTime? selectedDate;
  @override void initState() {
    super.initState();
    load();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted) return;
      showDialog<void>(
        context: context, barrierDismissible: false,
        builder: (dialogContext) => PopScope(canPop: false, child: AlertDialog(
          scrollable: true, title: const Text('Independent app notice'),
          content: const Text(unofficialAdvisory),
          actions: [FilledButton(onPressed: () => Navigator.of(dialogContext).pop(), child: const Text('Acknowledge'))],
        )),
      );
    });
  }
  Future<void> load() async {
    try {
      final values = await widget.store.load();
      if (mounted) setState(() { programs=values; loading=false; loadError=null; });
    } catch (_) {
      if (mounted) setState(() { loadError='Saved programs could not be read. No records were changed.'; loading=false; });
    }
  }
  Future<bool> save(List<Program> next) async {
    try {
      await widget.store.save(next);
      if(mounted) setState(()=>programs=next);
      return true;
    } catch (_) {
      if(mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content:Text('Unable to save. Please try again.')));
      return false;
    }
  }
  void navigate(int index) => setState(() {tab=index; selectedDate=null;});
  Future<void> edit({Program? program,String? type}) async {
    final updated=await Navigator.of(context).push<Program>(MaterialPageRoute(builder:(_)=>ProgramEditor(program:program,type:type??types.first)));
    if(updated!=null && await save([for(final p in programs)if(p.id!=updated.id)p,updated]) && mounted) {
      setState(() {tab=1; listTab=updated.archived?2:(DateUtils.dateOnly(updated.date).isBefore(DateUtils.dateOnly(DateTime.now()))?1:0); selectedDate=null;});
    }
  }
  Future<void> archive(Program p) async {
    await save(programs.map((v)=>v.id==p.id?v.withArchived(!p.archived):v).toList());
  }
  Future<void> duplicate(Program p) async {
    final copy=Program(id:DateTime.now().microsecondsSinceEpoch.toString(),title:p.title,type:p.type,date:p.date,time:p.time,location:p.location,items:[...p.items]);
    await edit(program:copy);
  }
  Future<void> remove(Program program) async {
    final yes=await showDialog<bool>(context:context,builder:(c)=>AlertDialog(title:const Text('Delete program?'),content:Text('Remove "${program.title}" and its saved attendance?'),actions:[TextButton(onPressed:()=>Navigator.pop(c,false),child:const Text('Cancel')),FilledButton(onPressed:()=>Navigator.pop(c,true),child:const Text('Delete'))]));
    if(yes==true) await save(programs.where((p)=>p.id!=program.id).toList());
  }
  Future<void> calendar() async {
    final date=await showDatePicker(context:context,initialDate:selectedDate??DateTime.now(),firstDate:DateTime(2000),lastDate:DateTime(2100));
    if(date!=null&&mounted)setState((){selectedDate=date;listTab=date.isBefore(DateUtils.dateOnly(DateTime.now()))?1:0;});
  }
  List<Program> get visiblePrograms {
    final today=DateUtils.dateOnly(DateTime.now());
    final list=programs.where((p) {
      if(listTab==2) return p.archived;
      if(p.archived) return false;
      if(selectedDate!=null) return DateUtils.isSameDay(p.date,selectedDate);
      final past=DateUtils.dateOnly(p.date).isBefore(today);
      return listTab==1?past:!past;
    }).toList();
    list.sort((a,b)=>listTab==1?b.date.compareTo(a.date):a.date.compareTo(b.date));
    return list;
  }
  @override Widget build(BuildContext context) => Scaffold(
    body: SafeArea(
      bottom:false,
      child: Column(children:[
        _PlannerHeader(tab:tab,onNavigate:navigate),
        Expanded(child:loading?const Center(child:CircularProgressIndicator()):loadError!=null?
          Center(child:Padding(padding:const EdgeInsets.all(20),child:Column(mainAxisSize:MainAxisSize.min,children:[Text(loadError!),TextButton(onPressed:load,child:const Text('Try again'))]))):
          LayoutBuilder(builder:(context, constraints) {
            final width=constraints.maxWidth;
            final horizontal=width<=360?10.0:width<=800?14.0:24.0;
            final contentWidth=(width-horizontal*2).clamp(0.0,1140.0);
            final narrow=contentWidth<=800;
            final stats=AttendanceSummary.fromPrograms(programs);
            return ListView(
              padding:EdgeInsets.symmetric(vertical:narrow?20:34,horizontal:horizontal),
              children:[Center(child:ConstrainedBox(constraints:const BoxConstraints(maxWidth:1140),child:Column(
                crossAxisAlignment:CrossAxisAlignment.stretch,children:[
                  if(tab==0)...[
                    _Hero(onNew:()=>navigate(2)),
                    const SizedBox(height:24),
                    _Heading(title:'Quick start',trailing:TextButton(onPressed:()=>navigate(2),child:const Text('View all templates ›',style:TextStyle(color:Color(0xff256185))))),
                    _TemplateGrid(types:types.take(5).toList(),onChoose:(type)=>edit(type:type)),
                    const SizedBox(height:24),
                  ],
                  if(tab==1) ...[
                    _Heading(title:'Programs',large:true,trailing:FilledButton.icon(onPressed:()=>navigate(2),icon:const Icon(Icons.add,size:19),label:const Text('New program'))),
                    const SizedBox(height:16),
                  ],
                  if(tab==0||tab==1)...[
                    _Heading(title:'My programs',trailing:OutlinedButton.icon(onPressed:calendar,icon:const Icon(Icons.calendar_today_outlined,size:16),label:const Text('Calendar'))),
                    if(selectedDate!=null) Align(alignment:Alignment.centerLeft,child:InputChip(label:Text(DateFormat.yMMMd().format(selectedDate!)),onDeleted:()=>setState(()=>selectedDate=null))),
                    Align(alignment:Alignment.centerLeft,child:_ProgramTabs(selected:listTab,onChange:(index)=>setState((){listTab=index;selectedDate=null;}))),
                    const SizedBox(height:12),
                    if(visiblePrograms.isEmpty) const _Panel(child:Text('No programs here yet.')),
                    for(final p in visiblePrograms) _ProgramRow(program:p,onEdit:()=>edit(program:p),onPreview:()=>Navigator.push(context,MaterialPageRoute(builder:(_)=>ProgramPreview(program:p))),onConduct:()=>Navigator.push(context,MaterialPageRoute(builder:(_)=>ProgramPreview(program:p,conduct:true))),onDuplicate:()=>duplicate(p),onArchive:()=>archive(p),onDelete:()=>remove(p)),
                    const SizedBox(height:18), _attendance(stats),
                  ] else if(tab==2)...[
                    const _Heading(title:'Templates',large:true),
                    const SizedBox(height:16),
                    _TemplateGrid(types:types,onChoose:(type)=>edit(type:type)),
                  ] else ...[
                    const _Heading(title:'Settings',large:true),
                    const SizedBox(height:16),
                    const _Panel(child:ListTile(contentPadding:EdgeInsets.zero,title:Text('Storage'),subtitle:Text('Programs and attendance are stored locally on this Android device.'),leading:Icon(Icons.cloud_off))),
                    const _Panel(child:ListTile(contentPadding:EdgeInsets.zero,title:Text('Privacy'),subtitle:Text('Attendance records only a total, not individual names. No account or network requests are needed.'),leading:Icon(Icons.privacy_tip_outlined))),
                    _Panel(child:ListTile(contentPadding:EdgeInsets.zero,title:const Text('About Ward Program Planner'),subtitle:const Text('Native Flutter Android preview · v0.1.1'),leading:SvgPicture.asset('assets/icon.svg',width:36,height:36))),
                  ],
                  const PlannerFooter(),
                ],
              )))],
            );
          }),
        ),
      ]),
    ),
  );
  Widget _attendance(AttendanceSummary stats)=>_Panel(child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[const Row(children:[Icon(Icons.people_outline),SizedBox(width:8),Expanded(child:Text('Attendance',style:TextStyle(fontWeight:FontWeight.w700,fontFamily:'Lora',fontSize:20)))]),const SizedBox(height:12),Wrap(spacing:24,runSpacing:12,children:[_metric('${stats.total}','Recorded attendees'),_metric('${stats.recorded}','Programs recorded'),_metric('${stats.unrecorded}','Not recorded')]),const SizedBox(height:8),const Text('Attendance totals count visits across programs, not unique people.',style:TextStyle(fontSize:12))]));
  Widget _metric(String value,String label)=>Column(crossAxisAlignment:CrossAxisAlignment.start,children:[Text(value,style:const TextStyle(fontSize:24,fontWeight:FontWeight.bold)),Text(label,style:const TextStyle(fontSize:12))]);
}
class _PlannerHeader extends StatelessWidget {
  const _PlannerHeader({required this.tab,required this.onNavigate});
  final int tab; final ValueChanged<int> onNavigate;
  @override Widget build(BuildContext context) => ColoredBox(color:navy,child:LayoutBuilder(builder:(context,c){
    final width=c.maxWidth;
    final small=width<=800;
    final nav=Row(mainAxisSize:small?MainAxisSize.max:MainAxisSize.min,children:[
      for(final (index,label,icon) in [(0,'Dashboard',Icons.dashboard_outlined),(1,'Programs',Icons.file_copy_outlined),(2,'Templates',Icons.dashboard_customize_outlined)])
        if(small) Expanded(child:_nav(index,label,icon,width)) else _nav(index,label,icon,width),
    ]);
    final brand=TextButton(onPressed:()=>onNavigate(0),style:TextButton.styleFrom(foregroundColor:Colors.white,padding:EdgeInsets.zero),child:Row(mainAxisSize:MainAxisSize.min,children:[
      SvgPicture.asset('assets/icon.svg',width:small?35:44,height:small?35:44),const SizedBox(width:4),Flexible(child:Text('Ward Planner',maxLines:1,overflow:TextOverflow.ellipsis,style:TextStyle(fontFamily:'Lora',fontSize:small?17:23,letterSpacing:-0.5))),
    ]));
    final tools=IconButton(onPressed:()=>onNavigate(3),tooltip:'Settings',icon:const Icon(Icons.settings_outlined,color:Colors.white),style:IconButton.styleFrom(minimumSize:const Size(44,44)));
    return Center(child:ConstrainedBox(constraints:const BoxConstraints(maxWidth:1140),child:Padding(padding:EdgeInsets.symmetric(horizontal:small?10:14),child:small?
      Column(mainAxisSize:MainAxisSize.min,children:[SizedBox(height:54,child:Row(children:[Expanded(child:brand),tools])),nav]):
      SizedBox(height:78,child:Row(children:[Expanded(child:brand),nav,const SizedBox(width:16),tools])))));
  }));
  Widget _nav(int index,String label,IconData icon,double width)=>Semantics(selected:tab==index,button:true,child:InkWell(onTap:()=>onNavigate(index),child:Container(
    height:48,padding:const EdgeInsets.symmetric(horizontal:3),decoration:BoxDecoration(border:Border(bottom:BorderSide(width:3,color:tab==index?gold:Colors.transparent))),
    child:Row(mainAxisAlignment:MainAxisAlignment.center,mainAxisSize:MainAxisSize.min,children:[if(width>550)...[Icon(icon,size:17,color:tab==index?Colors.white:const Color(0xffcedce5)),const SizedBox(width:5)],Flexible(child:Text(label,maxLines:1,overflow:TextOverflow.ellipsis,style:TextStyle(fontSize:15,fontWeight:FontWeight.w600,color:tab==index?Colors.white:const Color(0xffcedce5))))]),
  )));
}
class _Heading extends StatelessWidget {
 const _Heading({required this.title,this.trailing,this.large=false});final String title;final Widget? trailing;final bool large;
 @override Widget build(BuildContext context)=>Padding(padding:const EdgeInsets.only(bottom:12),child:Wrap(alignment:WrapAlignment.spaceBetween,crossAxisAlignment:WrapCrossAlignment.center,spacing:10,runSpacing:4,children:[Text(title,style:TextStyle(color:ink,fontFamily:'Lora',fontWeight:FontWeight.w500,fontSize:large?30:22,letterSpacing:-0.6)),if(trailing!=null) trailing!]));
}
class _Hero extends StatelessWidget {
 const _Hero({required this.onNew});final VoidCallback onNew;
 @override Widget build(BuildContext context)=>LayoutBuilder(builder:(context,c){
   final small=c.maxWidth<550;
   final titleSize=small?31.0:c.maxWidth<800?38.0:48.0;
   return ClipRRect(borderRadius:BorderRadius.circular(18),child:DecoratedBox(decoration:const BoxDecoration(color:Color(0xfffef5e6)),child:Stack(children:[
     Positioned.fill(child:ExcludeSemantics(child:Image.asset('assets/valley.webp',fit:BoxFit.cover,alignment:Alignment.centerRight,cacheWidth:960))),
     Positioned.fill(child:DecoratedBox(decoration:BoxDecoration(gradient:LinearGradient(begin:small?Alignment.topCenter:Alignment.centerLeft,end:small?Alignment.bottomCenter:Alignment.centerRight,colors:small?const [Color(0xfffff6e7),Color(0xeafff6e7),Color(0x30fff6e7)]:const [Color(0xfffff6e7),Color(0xd9fff8eb),Colors.transparent],stops:const [0,0.48,1])))),
     Padding(padding:EdgeInsets.symmetric(horizontal:small?20:42,vertical:small?26:40),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
       Row(children:[const Icon(Icons.calendar_today_outlined,size:14,color:Color(0xff896523)),const SizedBox(width:6),Expanded(child:Text(DateFormat('EEEE, MMMM d, y').format(DateTime.now()).toUpperCase(),style:const TextStyle(color:Color(0xff896523),fontSize:12,fontWeight:FontWeight.bold,letterSpacing:0.7)))]),
       const SizedBox(height:13),
       ConstrainedBox(constraints:BoxConstraints(maxWidth:small?c.maxWidth-40:c.maxWidth*0.7),child:Text('Ward Program Planner',style:TextStyle(fontFamily:'Lora',fontSize:titleSize,letterSpacing:-1.2,height:1.12,fontWeight:FontWeight.w500,color:ink))),
       const SizedBox(height:8),
       ConstrainedBox(constraints:BoxConstraints(maxWidth:small?c.maxWidth*0.62:c.maxWidth*0.55),child:const Text('Prepare and conduct your meetings and activities.',style:TextStyle(fontSize:16,color:Color(0xff496073)))),
       const SizedBox(height:23),
       FilledButton.icon(onPressed:onNew,style:FilledButton.styleFrom(backgroundColor:const Color(0xff173f60)),icon:const Icon(Icons.add,size:19),label:const Text('New program')),
     ])),
   ])));
 });
}
class _Panel extends StatelessWidget {
 const _Panel({required this.child});final Widget child;
 @override Widget build(BuildContext context)=>Container(margin:const EdgeInsets.only(bottom:12),padding:const EdgeInsets.all(14),decoration:BoxDecoration(color:Colors.white,border:Border.all(color:border),borderRadius:BorderRadius.circular(13)),child:child);
}
class _TemplateGrid extends StatelessWidget {
 const _TemplateGrid({required this.types,required this.onChoose});final List<String> types;final ValueChanged<String> onChoose;
 static const tones=[Color(0xffe7f1fb),Color(0xfff9efdb),Color(0xffe3f2ec),Color(0xffefebfb),Color(0xfffcece5)];
 static const iconsColors=[Color(0xff275f92),Color(0xffa07123),Color(0xff307c67),Color(0xff7253a0),Color(0xffaa593e)];
 static const icons=[Icons.church_outlined,Icons.menu_book_outlined,Icons.people_outline,Icons.wb_sunny_outlined,Icons.note_add_outlined];
 @override Widget build(BuildContext context)=>LayoutBuilder(builder:(context,c){
   final columns=c.maxWidth>1000?5:c.maxWidth>800?3:2;
   const gap=12.0;final cell=((c.maxWidth-gap*(columns-1))/columns).clamp(0.0,double.infinity).toDouble();
   return Wrap(spacing:gap,runSpacing:gap,children:[
     for(var i=0;i<types.length;i++) SizedBox(width:(columns==2&&i==types.length-1&&types.length.isOdd)?c.maxWidth:cell,child:Material(color:Colors.white,shape:RoundedRectangleBorder(borderRadius:BorderRadius.circular(13),side:const BorderSide(color:border)),child:InkWell(borderRadius:BorderRadius.circular(13),onTap:()=>onChoose(types[i]),child:Padding(padding:const EdgeInsets.all(14),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
       Row(children:[Container(width:46,height:46,decoration:BoxDecoration(color:tones[i%5],borderRadius:BorderRadius.circular(12)),child:Icon(icons[i%5],size:26,color:iconsColors[i%5])),const Spacer(),const Icon(Icons.chevron_right,color:Color(0xff8498a8),size:19)]),
       const SizedBox(height:13),Text(types[i],style:const TextStyle(color:ink,fontSize:16,fontWeight:FontWeight.w600)),
     ]))))),
   ]);
 });
}
class _ProgramTabs extends StatelessWidget {
 const _ProgramTabs({required this.selected,required this.onChange});final int selected;final ValueChanged<int> onChange;
 @override Widget build(BuildContext context)=>DecoratedBox(decoration:BoxDecoration(color:const Color(0xffe9eef2),borderRadius:BorderRadius.circular(9)),child:Padding(padding:const EdgeInsets.all(4),child:Wrap(spacing:1,children:[
   for(final (i,label) in [(0,'Upcoming'),(1,'Past'),(2,'Archived')]) TextButton(onPressed:()=>onChange(i),style:TextButton.styleFrom(minimumSize:const Size(50,36),padding:const EdgeInsets.symmetric(horizontal:10),foregroundColor:selected==i?navy:const Color(0xff546779),backgroundColor:selected==i?Colors.white:Colors.transparent,shape:RoundedRectangleBorder(borderRadius:BorderRadius.circular(6))),child:Text(label,style:const TextStyle(fontSize:14))),
 ])));
}
class _ProgramRow extends StatelessWidget {
 const _ProgramRow({required this.program,required this.onEdit,required this.onPreview,required this.onConduct,required this.onDuplicate,required this.onArchive,required this.onDelete});
 final Program program;final VoidCallback onEdit,onPreview,onConduct,onDuplicate,onArchive,onDelete;
 @override Widget build(BuildContext context)=>_Panel(child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
   Row(crossAxisAlignment:CrossAxisAlignment.center,children:[
     Container(width:60,padding:const EdgeInsets.symmetric(vertical:8),decoration:BoxDecoration(color:const Color(0xffe7f1fb),borderRadius:BorderRadius.circular(10)),child:Column(children:[Text(DateFormat.MMM().format(program.date).toUpperCase(),style:const TextStyle(color:Color(0xff30628b),fontSize:12,letterSpacing:1,fontWeight:FontWeight.bold)),Text('${program.date.day}',style:const TextStyle(color:Color(0xff275f92),fontFamily:'Lora',fontSize:25))])),
     const SizedBox(width:12),
     Expanded(child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
       InkWell(onTap:onEdit,child:Text(program.title,style:const TextStyle(fontWeight:FontWeight.w600,fontSize:18,color:ink))),
       const SizedBox(height:5),
       Wrap(spacing:6,runSpacing:3,crossAxisAlignment:WrapCrossAlignment.center,children:[const Icon(Icons.calendar_today_outlined,size:13,color:Color(0xff5c7182)),Text(DateFormat.EEEE().format(program.date),style:const TextStyle(fontSize:13,color:Color(0xff5c7182))),const Text('·'),const Icon(Icons.schedule,size:13,color:Color(0xff5c7182)),Text(program.time,style:const TextStyle(fontSize:13,color:Color(0xff5c7182))),if(program.location.isNotEmpty)Text('· ${program.location}',style:const TextStyle(fontSize:13,color:Color(0xff5c7182)))]),
       const SizedBox(height:4),
       Text(program.attendance==null?'Attendance not recorded':'${program.attendance} attended',style:const TextStyle(fontSize:13,color:Color(0xff5c7182))),
     ])),
   ]),
   const SizedBox(height:13),
   Row(children:[
     OutlinedButton(onPressed:onPreview,style:OutlinedButton.styleFrom(minimumSize:const Size(42,42),padding:EdgeInsets.zero),child:const Icon(Icons.description_outlined,size:18,semanticLabel:'Preview agenda')),
     const SizedBox(width:6),
     Expanded(child:OutlinedButton(onPressed:onEdit,style:OutlinedButton.styleFrom(padding:const EdgeInsets.symmetric(horizontal:3),minimumSize:const Size(0,42)),child:const Text('Edit'))),
     const SizedBox(width:6),
     Expanded(flex:2,child:FilledButton(onPressed:onConduct,style:FilledButton.styleFrom(padding:const EdgeInsets.symmetric(horizontal:3),minimumSize:const Size(0,42)),child:const Text('Conduct'))),
     PopupMenuButton<String>(tooltip:'Program menu',onSelected:(v){switch(v){case 'duplicate':onDuplicate();break;case 'archive':onArchive();break;case 'delete':onDelete();break;}},itemBuilder:(_)=>[const PopupMenuItem(value:'duplicate',child:Text('Duplicate')),PopupMenuItem(value:'archive',child:Text(program.archived?'Restore':'Archive')),const PopupMenuItem(value:'delete',child:Text('Delete'))]),
   ]),
 ]));
}
class ProgramEditor extends StatefulWidget{
  const ProgramEditor({super.key,this.program,required this.type});final Program? program;final String type;
  @override State<ProgramEditor> createState()=>_ProgramEditorState();
}
class _ProgramEditorState extends State<ProgramEditor>{
  final form=GlobalKey<FormState>();late final TextEditingController title,location,attendance;late String type;late DateTime date;late TimeOfDay time;late List<ProgramItem> items;
  @override void initState(){super.initState();final p=widget.program;type=p?.type??widget.type;title=TextEditingController(text:p?.title??type);location=TextEditingController(text:p?.location??'');attendance=TextEditingController(text:p?.attendance?.toString()??'');date=p?.date??DateTime.now();final parts=(p?.time??'09:00').split(':');final hour=parts.isNotEmpty?int.tryParse(parts[0]):null;final minute=parts.length>1?int.tryParse(parts[1]):null;time=TimeOfDay(hour:hour!=null&&hour>=0&&hour<24?hour:9,minute:minute!=null&&minute>=0&&minute<60?minute:0);items=[...(p?.items??defaultItems(type))];}
  @override void dispose(){title.dispose();location.dispose();attendance.dispose();super.dispose();}
  Future<void> changeItem({int? index}) async {
    final result=await showDialog<ProgramItem>(
      context:context,
      builder:(_)=>_ProgramItemDialog(item:index==null?null:items[index]),
    );
    if(result!=null&&mounted)setState((){if(index==null){items.add(result);}else{items[index]=result;}});
  }
  void submit(){if(!form.currentState!.validate())return;Navigator.pop(context,Program(id:widget.program?.id??DateTime.now().microsecondsSinceEpoch.toString(),title:title.text.trim(),type:type,date:date,time:'${time.hour.toString().padLeft(2,'0')}:${time.minute.toString().padLeft(2,'0')}',location:location.text.trim(),archived:widget.program?.archived??false,attendance:attendance.text.isEmpty?null:int.parse(attendance.text),items:items));}
  @override Widget build(BuildContext context)=>Scaffold(appBar:AppBar(title:const Text('Program Editor'),actions:[TextButton(onPressed:submit,child:const Text('Save',style:TextStyle(color:Colors.white)))]),body:SafeArea(child:Center(child:ConstrainedBox(constraints:const BoxConstraints(maxWidth:760),child:Form(key:form,child:ListView(padding:const EdgeInsets.all(16),children:[
    Text('Program details',style:Theme.of(context).textTheme.titleLarge),const SizedBox(height:12),
    TextFormField(controller:title,decoration:const InputDecoration(labelText:'Program title'),validator:(v)=>v==null||v.trim().isEmpty?'Enter a title':null),const SizedBox(height:12),
    DropdownButtonFormField<String>(isExpanded:true,initialValue:types.contains(type)?type:null,decoration:const InputDecoration(labelText:'Program type'),items:types.map((v)=>DropdownMenuItem(value:v,child:Text(v))).toList(),onChanged:(v){if(v!=null)setState(()=>type=v);}),
    const SizedBox(height:12),Wrap(spacing:8,runSpacing:8,children:[OutlinedButton.icon(onPressed:()async{final d=await showDatePicker(context:context,initialDate:date,firstDate:DateTime(2000),lastDate:DateTime(2100));if(d!=null&&mounted)setState(()=>date=d);},icon:const Icon(Icons.calendar_today),label:Text(DateFormat.yMMMd().format(date))),OutlinedButton.icon(onPressed:()async{final t=await showTimePicker(context:context,initialTime:time);if(t!=null&&mounted)setState(()=>time=t);},icon:const Icon(Icons.schedule),label:Text(time.format(context)))]),
    const SizedBox(height:12),TextFormField(controller:location,decoration:const InputDecoration(labelText:'Location')),const SizedBox(height:16),
    Card(child:Padding(padding:const EdgeInsets.all(14),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[const Row(children:[Icon(Icons.people_outline),SizedBox(width:8),Expanded(child:Text('Attendance',style:TextStyle(fontSize:20,fontFamily:'Lora',fontWeight:FontWeight.w600)))]),const SizedBox(height:8),const Text('Enter the total number of people who attended. Leave blank if not yet recorded.'),const SizedBox(height:12),TextFormField(controller:attendance,keyboardType:TextInputType.number,inputFormatters:[FilteringTextInputFormatter.digitsOnly,LengthLimitingTextInputFormatter(6)],decoration:const InputDecoration(labelText:'Number attended',hintText:'e.g. 10'),validator:(v)=>v==null||v.isEmpty||(int.tryParse(v)!=null&&Program.validAttendance(int.tryParse(v)))?null:'Enter 0–999999'),if(attendance.text.isNotEmpty)TextButton(onPressed:()=>setState(()=>attendance.clear()),child:const Text('Clear attendance'))]))),
    const SizedBox(height:16),Row(children:[Expanded(child:Text('Program items',style:Theme.of(context).textTheme.titleLarge)),TextButton.icon(onPressed:()=>changeItem(),icon:const Icon(Icons.add),label:const Text('Add item'))]),
    for(var i=0;i<items.length;i++)Card(child:ListTile(title:Text(items[i].heading),subtitle:items[i].detail.isEmpty?null:Text(items[i].detail),onTap:()=>changeItem(index:i),trailing:IconButton(tooltip:'Remove item',icon:const Icon(Icons.delete_outline),onPressed:()=>setState(()=>items.removeAt(i))))),
    const SizedBox(height:12),FilledButton.icon(onPressed:submit,icon:const Icon(Icons.check),label:const Text('Save program')),const PlannerFooter()
  ]))))));
}
class _ProgramItemDialog extends StatefulWidget {
  const _ProgramItemDialog({this.item});
  final ProgramItem? item;
  @override State<_ProgramItemDialog> createState()=>_ProgramItemDialogState();
}
class _ProgramItemDialogState extends State<_ProgramItemDialog> {
  late final TextEditingController heading,detail;
  @override void initState(){super.initState();heading=TextEditingController(text:widget.item?.heading??'');detail=TextEditingController(text:widget.item?.detail??'');}
  @override void dispose(){heading.dispose();detail.dispose();super.dispose();}
  @override Widget build(BuildContext context)=>AlertDialog(scrollable:true,title:Text(widget.item==null?'Add program item':'Edit program item'),content:Column(mainAxisSize:MainAxisSize.min,children:[
    TextField(controller:heading,decoration:const InputDecoration(labelText:'Item title')),
    const SizedBox(height:12),TextField(controller:detail,decoration:const InputDecoration(labelText:'Name or details')),
  ]),actions:[TextButton(onPressed:()=>Navigator.pop(context),child:const Text('Cancel')),FilledButton(onPressed:(){if(heading.text.trim().isNotEmpty) Navigator.pop(context,ProgramItem(heading.text.trim(),detail.text.trim()));},child:const Text('Save'))]);
}
class ProgramPreview extends StatelessWidget{
  const ProgramPreview({super.key,required this.program,this.conduct=false});final Program program;final bool conduct;
  @override Widget build(BuildContext context)=>Scaffold(appBar:AppBar(title:Text(conduct?'Conduct program':'Agenda')),body:SafeArea(child:Center(child:ConstrainedBox(constraints:const BoxConstraints(maxWidth:720),child:ListView(padding:const EdgeInsets.all(16),children:[Card(child:Container(padding:const EdgeInsets.all(22),decoration:BoxDecoration(border:Border.all(color:gold,width:2),borderRadius:BorderRadius.circular(12)),child:Column(children:[SvgPicture.asset('assets/icon.svg',width:48,height:48),const SizedBox(height:12),Text(program.title,textAlign:TextAlign.center,style:Theme.of(context).textTheme.headlineMedium),Text(DateFormat.yMMMMd().format(program.date)),Text(program.time),if(program.location.isNotEmpty)Text(program.location),const Divider(color:gold),for(final item in program.items)Padding(padding:const EdgeInsets.symmetric(vertical:6),child:Row(crossAxisAlignment:CrossAxisAlignment.start,children:[Expanded(child:Text(item.heading,style:const TextStyle(fontWeight:FontWeight.w600))),if(item.detail.isNotEmpty)Expanded(child:Text(item.detail,textAlign:TextAlign.end))]))]))),const PlannerFooter()])))));
}
