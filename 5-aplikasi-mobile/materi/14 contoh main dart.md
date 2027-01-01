```dart

import 'package:material_ui/material_ui.dart';

void main() => runApp(const CatatTugasApp());

class CatatTugasApp extends StatelessWidget {
  const CatatTugasApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'CatatTugas',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(colorSchemeSeed: Colors.teal),
      home: const TugasPage(),
    );
  }
}

class Tugas {
  Tugas(this.judul);

  final String judul;
  bool selesai = false;
}

class TugasPage extends StatefulWidget {
  const TugasPage({super.key});

  @override
  State<TugasPage> createState() => _TugasPageState();
}

class _TugasPageState extends State<TugasPage> {
  final _judul = TextEditingController();
  final List<Tugas> _daftar = [];
  String? _galat;

  @override
  void dispose() {
    _judul.dispose();
    super.dispose();
  }

  void _tambah() {
    final judul = _judul.text.trim();
    setState(() {
      if (judul.isEmpty) {
        _galat = 'Judul wajib diisi';
        return;
      }
      _galat = null;
      _daftar.add(Tugas(judul));
      _judul.clear();
    });
  }

  @override
  Widget build(BuildContext context) {
    final sisa = _daftar.where((tugas) => !tugas.selesai).length;

    return Scaffold(
      appBar: AppBar(title: const Text('CatatTugas')),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            // identifier dibaca Maestro sebagai "id".
            Semantics(
              identifier: 'input_judul',
              child: TextField(
                controller: _judul,
                decoration: InputDecoration(
                  labelText: 'Judul tugas',
                  errorText: _galat,
                  border: const OutlineInputBorder(),
                ),
              ),
            ),
            const SizedBox(height: 12),
            FilledButton(onPressed: _tambah, child: const Text('Tambah')),
            const SizedBox(height: 12),
            Text('Belum selesai: $sisa'),
            Expanded(
              child: _daftar.isEmpty
                  ? const Center(child: Text('Belum ada tugas'))
                  : ListView.builder(
                      itemCount: _daftar.length,
                      itemBuilder: (context, i) => _baris(_daftar[i], i),
                    ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _baris(Tugas tugas, int i) {
    return Row(
      children: [
        Semantics(
          identifier: 'centang_$i',
          child: Checkbox(
            value: tugas.selesai,
            onChanged: (nilai) => setState(() => tugas.selesai = nilai!),
          ),
        ),
        Expanded(child: Text(tugas.judul)),
        Semantics(
          identifier: 'hapus_$i',
          child: IconButton(
            tooltip: 'Hapus',
            icon: const Icon(Icons.delete_outline),
            onPressed: () => setState(() => _daftar.removeAt(i)),
          ),
        ),
      ],
    );
  }
}
```
