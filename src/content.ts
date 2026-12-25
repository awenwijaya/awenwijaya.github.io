// Everything a visitor can learn, in English and Indonesian.
// To change your portfolio, edit this file: the 3D world only refers to the ids.

export type Lang = 'en' | 'id';
export type Text = Record<Lang, string>;
export type RealmId =
  | 'asgard' | 'vanaheim' | 'alfheim' | 'midgard' | 'jotunheim' | 'svartalfheim' | 'niflheim' | 'muspelheim' | 'helheim';

export interface Find {
  id: string;
  realm: RealmId;
  kind: 'about' | 'job' | 'project' | 'skills';
  title: string;
  /** The object it is hidden in. */
  relic: Text;
  /** Why this object: the myth it borrows. */
  myth: Text;
  hint: Text;
  org?: string;
  when?: Text;
  terms?: Text;
  lead: Text;
  body?: Text[];
  points?: Text[];
  stat?: { value: string; label: Text };
  built?: string;
  platforms?: string;
  images?: { src: string; alt: Text }[];
  wide?: boolean;
  /** Pixel size of the images, so the page keeps their place before they load. Default 591 x 1280. */
  size?: [number, number];
  link?: { href: string; label: string };
  groups?: { name: Text; items: string[] }[];
}

export interface Realm {
  id: RealmId;
  name: string;
  /** Old Norse, spelled for the rune converter. */
  norse: string;
  line: Text;
}

export const profile = {
  name: 'Awen Hariwijaya',
  role: { en: 'Mobile app developer and AI automation engineer', id: 'Mobile app developer dan AI automation engineer' } as Text,
  place: { en: 'Denpasar, Bali, Indonesia', id: 'Denpasar, Bali, Indonesia' } as Text,
  email: 'hariwijayaawen@gmail.com',
  phone: '+62 812 27000362',
  linkedin: 'https://linkedin.com/in/awenwijaya',
  github: 'https://github.com/awenwijaya',
};

export const realms: Realm[] = [
  { id: 'asgard', name: 'Asgard', norse: 'askarþr', line: { en: 'Home of the Æsir. Odin watches every world from here.', id: 'Rumah para Æsir. Dari sini Odin mengawasi semua alam.' } },
  { id: 'vanaheim', name: 'Vanaheim', norse: 'uanahaimR', line: { en: 'Land of the Vanir, gods of harvest, sea and trade.', id: 'Negeri para Vanir, dewa panen, laut, dan perdagangan.' } },
  { id: 'alfheim', name: 'Alfheim', norse: 'alfhaimR', line: { en: 'Where the light-elves live, fairer to look at than the sun.', id: 'Tempat tinggal peri cahaya, lebih elok dipandang dari matahari.' } },
  { id: 'midgard', name: 'Midgard', norse: 'miþkarþr', line: { en: 'The human world, with the serpent Jörmungandr around it.', id: 'Dunia manusia, dilingkari ular Jörmungandr.' } },
  { id: 'jotunheim', name: 'Jotunheim', norse: 'iutunhaimR', line: { en: 'Giant country. Some of the mountains are sitting down.', id: 'Negeri raksasa. Sebagian gunungnya sedang duduk.' } },
  { id: 'svartalfheim', name: 'Svartalfheim', norse: 'suartalfahaimR', line: { en: 'The dwarves’ workshop, where Mjölnir was made.', id: 'Bengkel para kurcaci, tempat Mjölnir ditempa.' } },
  { id: 'niflheim', name: 'Niflheim', norse: 'niflhaimR', line: { en: 'Ice and mist. Every river starts at its spring.', id: 'Es dan kabut. Semua sungai berawal dari mata airnya.' } },
  { id: 'muspelheim', name: 'Muspelheim', norse: 'musbilshaimR', line: { en: 'The world of fire, guarded by Surtr and his sword.', id: 'Dunia api, dijaga Surtr dengan pedangnya.' } },
  { id: 'helheim', name: 'Helheim', norse: 'hilhaimR', line: { en: 'Over the golden bridge, where finished things rest.', id: 'Di seberang jembatan emas, tempat yang sudah usai beristirahat.' } },
];

const shot = (src: string, en: string, id: string) => ({ src: `img/${src}.webp`, alt: { en, id } });

export const finds: Find[] = [
  {
    id: 'awen', realm: 'midgard', kind: 'about', title: 'Awen Hariwijaya',
    relic: { en: 'The runestone', id: 'Batu rune' },
    myth: { en: 'Vikings raised runestones so a traveller would know who lived here. The red runes on this one spell “auin”.', id: 'Bangsa Viking mendirikan batu rune agar pengelana tahu siapa yang tinggal di sini. Rune merah di batu ini terbaca “auin”.' },
    hint: { en: 'Left of the path, close to where you arrived. Look for red paint.', id: 'Di kiri jalan, dekat tempatmu tiba. Cari cat merah.' },
    lead: {
      en: 'I’m a software developer with 3+ years of experience building and shipping mobile apps for Android and iOS with Flutter.',
      id: 'Saya software developer dengan pengalaman 3+ tahun membangun dan merilis aplikasi mobile Android dan iOS dengan Flutter.',
    },
    body: [
      { en: 'From early MVPs to production apps with real users, I turn business requirements into solutions that are clean, scalable and easy to maintain.', id: 'Dari MVP awal sampai aplikasi produksi yang dipakai pengguna nyata, saya mengubah kebutuhan bisnis menjadi solusi yang rapi, skalabel, dan mudah dirawat.' },
      { en: 'Now I’m expanding into AI engineering: intelligent automation that improves how a business runs day to day.', id: 'Kini saya merambah AI engineering: otomasi cerdas yang memperbaiki jalannya bisnis sehari-hari.' },
    ],
  },
  {
    id: 'sirada', realm: 'midgard', kind: 'project', title: 'SiRada',
    relic: { en: 'The horn at the thing-stead', id: 'Terompet di lingkaran thing' },
    myth: { en: 'A “thing” was the village assembly, called together by horn. SiRada does that job for a Balinese customary village.', id: '“Thing” adalah musyawarah desa yang dipanggil dengan terompet. SiRada menjalankan tugas itu untuk desa adat di Bali.' },
    hint: { en: 'North-east, past the longhouses: a ring of standing stones.', id: 'Timur laut, lewat rumah panjang: lingkaran batu berdiri.' },
    lead: { en: 'A letter system for the Desa Adat, the customary village.', id: 'Sistem surat untuk Desa Adat.' },
    body: [{ en: 'The village administration sends official letters and announcements to residents, who can also follow news and event schedules in the app.', id: 'Administrasi desa adat mendistribusikan surat resmi dan pengumuman, dan warga bisa mengikuti pengumuman serta jadwal kegiatan dari aplikasi.' }],
    built: 'Flutter, Dart',
    size: [591, 1051],
    images: [
      shot('sirada-1', 'SiRada home screen with user and letter management', 'Layar utama SiRada dengan manajemen pengguna dan surat'),
      shot('sirada-2', 'A letter from Desa Adat Sesetan in SiRada', 'Surat dari Desa Adat Sesetan di SiRada'),
      shot('sirada-3', 'SiRada event calendar by month', 'Kalender kegiatan bulanan SiRada'),
    ],
  },
  {
    id: 'infashion', realm: 'asgard', kind: 'job', title: 'AI Automation Engineer',
    org: 'PT In Fashion', when: { en: 'Oct 2026 – present', id: 'Okt 2026 – sekarang' }, terms: { en: 'Full-time, on-site', id: 'Penuh waktu, on-site' },
    relic: { en: 'The ravens’ perch', id: 'Tenggeran para gagak' },
    myth: { en: 'Odin’s ravens, Thought and Memory, do the rounds so he doesn’t have to. Muninn is already home. Huginn’s spot is empty, because he is out showing you around.', id: 'Gagak Odin, Pikiran dan Ingatan, berkeliling supaya ia tak perlu. Muninn sudah pulang. Tempat Huginn kosong karena ia sedang menemanimu.' },
    hint: { en: 'West of the hall: a black bird on a pillar, next to an empty place.', id: 'Di barat aula: seekor burung hitam di atas pilar, di sebelah tempat kosong.' },
    lead: { en: 'I build the AI-powered system that automates business flows the company used to handle by hand.', id: 'Saya membangun sistem berbasis AI yang mengotomatiskan alur bisnis yang sebelumnya dikerjakan manual.' },
    points: [
      { en: 'Identify which manual steps to automate, and where AI adds the most value.', id: 'Menentukan langkah manual mana yang perlu diotomatiskan dan di mana AI paling berguna.' },
      { en: 'Develop the system in Python and integrate LLM APIs into the automated flows.', id: 'Mengembangkan sistem dengan Python dan mengintegrasikan LLM API ke alur otomatisnya.' },
    ],
    built: 'Python, LLM APIs',
  },
  {
    id: 'tracker', realm: 'asgard', kind: 'project', title: 'Production Tracker',
    relic: { en: 'Hliðskjálf, the high seat', id: 'Hliðskjálf, takhta tertinggi' },
    myth: { en: 'Whoever sits here sees every world at once. On a factory floor, that is a live dashboard.', id: 'Siapa pun yang duduk di sini melihat semua alam sekaligus. Di lantai pabrik, itulah dashboard langsung.' },
    hint: { en: 'Up. Stairs wind around the crag east of Valhalla, all the way to Odin’s seat.', id: 'Ke atas. Tangganya melingkari tebing di timur Valhalla sampai ke takhta Odin.' },
    lead: { en: 'Replaces the Excel scan macros used in a factory.', id: 'Pengganti macro scan Excel di pabrik.' },
    body: [{ en: 'Every scan goes straight into the database and shows on the line dashboard in under a second. Android phones act as the scanners, and scanning keeps working offline.', id: 'Setiap scan langsung masuk database dan tampil di dashboard line dalam kurang dari satu detik, dengan HP Android sebagai scanner dan tetap jalan saat offline.' }],
    stat: { value: '< 1 s', label: { en: 'from scan to dashboard', id: 'dari scan sampai dashboard' } },
    built: 'React, FastAPI, PostgreSQL',
  },
  {
    id: 'jus', realm: 'vanaheim', kind: 'project', title: 'Jus Masa Lalu',
    relic: { en: 'Freyr’s fruit press', id: 'Alat peras buah Freyr' },
    myth: { en: 'Freyr decides when the fields give fruit. Someone still has to press it and bring it to your door.', id: 'Freyr menentukan kapan ladang berbuah. Tetap perlu ada yang memerasnya dan mengantarnya ke pintumu.' },
    hint: { en: 'West of the path, where the fruit baskets are.', id: 'Di barat jalan, di dekat keranjang buah.' },
    lead: { en: 'Order juice and other menu items for delivery or pickup, and skip the queue at the stand.', id: 'Pesan jus dan menu lain untuk delivery atau ambil di toko tanpa antre.' },
    body: [{ en: 'A loyalty programme awards points from past purchases, redeemable for products, and vouchers apply at checkout.', id: 'Program loyalitas memberi poin dari riwayat pembelian yang bisa ditukar produk, dan voucher bisa dipakai saat checkout.' }],
    built: 'Flutter, GetX',
    images: [
      shot('jus-1', 'Jus Masa Lalu home with points balance and pickup or delivery', 'Beranda Jus Masa Lalu dengan saldo poin dan pilihan pickup atau delivery'),
      shot('jus-2', 'Jus Masa Lalu pickup menu', 'Menu pickup Jus Masa Lalu'),
      shot('jus-3', 'Jus Masa Lalu order status', 'Status pesanan Jus Masa Lalu'),
    ],
  },
  {
    id: 'baiko', realm: 'vanaheim', kind: 'project', title: 'BAIKO',
    relic: { en: 'Njörðr’s cargo', id: 'Muatan kapal Njörðr' },
    myth: { en: 'Njörðr rules sea trade and is generous to merchants. His harbour is stacked with goods waiting to go.', id: 'Njörðr menguasai perdagangan laut dan murah hati pada pedagang. Pelabuhannya penuh barang siap kirim.' },
    hint: { en: 'Follow the striped sail to the harbour and check the crates.', id: 'Ikuti layar bergaris ke pelabuhan, lalu periksa peti-petinya.' },
    lead: { en: 'An e-commerce app designed around customer convenience.', id: 'Aplikasi e-commerce yang berfokus pada kenyamanan pelanggan.' },
    body: [{ en: 'Its Shopping List lets customers save products and check them out whenever they are ready. The app is fully multilingual.', id: 'Fitur Shopping List menyimpan produk untuk di-checkout kapan saja. Aplikasinya sepenuhnya multibahasa.' }],
    built: 'Flutter, GetX', platforms: 'Google Play, App Store',
    images: [
      shot('baiko-1', 'BAIKO home screen with promotions and product cards', 'Layar utama BAIKO dengan promo dan kartu produk'),
      shot('baiko-2', 'BAIKO product page', 'Halaman produk BAIKO'),
      shot('baiko-3', 'BAIKO cart and checkout', 'Keranjang dan checkout BAIKO'),
    ],
  },
  {
    id: 'kalani', realm: 'alfheim', kind: 'project', title: 'Kalani Blooms',
    relic: { en: 'The open blossom', id: 'Bunga yang mekar' },
    myth: { en: 'Alfheim was given to Freyr as a gift. Flowers still make a good one.', id: 'Alfheim dulu diberikan kepada Freyr sebagai hadiah. Bunga masih jadi hadiah yang bagus.' },
    hint: { en: 'Take the left fork, under the living arch.', id: 'Ambil cabang kiri, lewat bawah gapura hidup.' },
    lead: { en: 'Company profile site for a gift and flower gallery in Bali.', id: 'Website company profile untuk galeri hadiah dan bunga di Bali.' },
    body: [{ en: 'Visitors explore services and collections, from fresh and artificial bouquets to flower boxes and standing arrangements, and place an order.', id: 'Pengunjung menjelajahi layanan dan koleksi, dari buket segar dan artifisial sampai flower box dan standing flower, lalu memesan.' }],
    built: 'Next.js, TypeScript', wide: true, size: [1144, 580],
    link: { href: 'https://kalaniblooms.com', label: 'kalaniblooms.com' },
    images: [
      shot('kalani-1', 'Kalani Blooms home page', 'Beranda Kalani Blooms'),
      shot('kalani-2', 'Kalani Blooms services section', 'Bagian layanan Kalani Blooms'),
      shot('kalani-3', 'Kalani Blooms order section', 'Bagian pemesanan Kalani Blooms'),
    ],
  },
  {
    id: 'infoproduk', realm: 'alfheim', kind: 'project', title: 'InfoProduk.id',
    relic: { en: 'The reading-stone', id: 'Batu pembaca' },
    myth: { en: 'Elves read with light. Look at the dark pillars from the front: you have seen that pattern on a cereal box.', id: 'Peri membaca dengan cahaya. Lihat pilar gelapnya dari depan: pola itu pernah kamu lihat di kotak sereal.' },
    hint: { en: 'Take the right fork. A red beam is sweeping some pillars.', id: 'Ambil cabang kanan. Ada berkas merah menyapu deretan pilar.' },
    lead: { en: 'Scan a barcode and see the product’s details instantly.', id: 'Cek detail produk secara instan dengan memindai barcode.' },
    body: [{ en: 'Barcodes can be scanned with the camera, typed in, or read from an image saved on the device.', id: 'Barcode bisa dibaca lewat kamera, input manual, atau gambar yang tersimpan di perangkat.' }],
    built: 'Flutter, GetX', platforms: 'Google Play',
    images: [
      shot('infoproduk-1', 'InfoProduk.id start screen', 'Layar awal InfoProduk.id'),
      shot('infoproduk-2', 'InfoProduk.id barcode scanner', 'Pemindai barcode InfoProduk.id'),
      shot('infoproduk-3', 'InfoProduk.id product detail', 'Detail produk InfoProduk.id'),
    ],
  },
  {
    id: 'jangkar', realm: 'svartalfheim', kind: 'job', title: 'Mobile Application Developer',
    org: 'PT Jangkar Teknologi Indonesia', when: { en: 'Oct 2022 – Jun 2026', id: 'Okt 2022 – Jun 2026' }, terms: { en: 'Contract, remote', id: 'Kontrak, remote' },
    relic: { en: 'The anchor on the anvil', id: 'Jangkar di atas paron' },
    myth: { en: '“Jangkar” is Indonesian for anchor. This one took more than three years to forge.', id: 'Jangkar sungguhan, ditempa para kurcaci. Yang ini makan waktu lebih dari tiga tahun.' },
    hint: { en: 'Straight ahead, in front of the furnace. It is still hot.', id: 'Lurus ke depan, di muka tungku. Masih panas.' },
    lead: { en: 'I built the company’s mobile app from the ground up in Flutter and Dart, with Clean Architecture and BLoC.', id: 'Saya membangun aplikasi mobile perusahaan dari nol dengan Flutter dan Dart, memakai Clean Architecture dan BLoC.' },
    stat: { value: '400+', label: { en: 'users moved off paper for expenses, reimbursements, approvals, leave and attendance', id: 'pengguna beralih dari kertas untuk biaya, reimbursement, approval, cuti, dan absensi' } },
    points: [
      { en: 'Designed UI flows that keep complex processes simple for non-technical users.', id: 'Merancang alur UI yang membuat proses rumit tetap sederhana bagi pengguna nonteknis.' },
      { en: 'Integrated REST APIs for real-time data sync.', id: 'Mengintegrasikan REST API untuk sinkronisasi data real-time.' },
      { en: 'Owned the Android and iOS release cycle, from build and testing to post-launch support.', id: 'Memegang siklus rilis Android dan iOS, dari build dan testing sampai dukungan pascarilis.' },
      { en: 'Reduced user-reported issues through proactive troubleshooting and steady improvements.', id: 'Mengurangi laporan masalah dari pengguna lewat troubleshooting proaktif dan perbaikan rutin.' },
    ],
    built: 'Flutter, Dart, Clean Architecture, BLoC, REST APIs', platforms: 'Android, iOS',
  },
  {
    id: 'toolkit', realm: 'svartalfheim', kind: 'skills', title: 'Toolkit',
    relic: { en: 'The smith’s wall of tools', id: 'Dinding perkakas pandai besi' },
    myth: { en: 'The dwarves Brokkr and Sindri made Mjölnir at a bench like this. Good work starts with knowing your tools.', id: 'Kurcaci Brokkr dan Sindri membuat Mjölnir di meja seperti ini. Karya bagus dimulai dari mengenal perkakasnya.' },
    hint: { en: 'East of the forge. Every tool hangs in its place.', id: 'Di timur tempa. Semua perkakas tergantung di tempatnya.' },
    lead: { en: 'What I reach for, by kind of work.', id: 'Yang saya pakai, menurut jenis pekerjaannya.' },
    groups: [
      { name: { en: 'Mobile', id: 'Mobile' }, items: ['Flutter & Dart', 'GetX', 'BLoC', 'Clean Architecture', 'Google Play & App Store'] },
      { name: { en: 'AI and automation', id: 'AI dan otomasi' }, items: ['Python', 'LLM APIs', 'FastAPI', 'Google Apps Script', 'Google Sheets'] },
      { name: { en: 'Web and backend', id: 'Web dan backend' }, items: ['Next.js', 'React', 'TypeScript', 'REST APIs', 'PostgreSQL'] },
    ],
  },
  {
    id: 'storefront', realm: 'jotunheim', kind: 'project', title: 'Storefront Web',
    relic: { en: 'Skrýmir’s glove', id: 'Sarung tangan Skrýmir' },
    myth: { en: 'Thor once spent the night in a strange hall with a side room. By daylight it was a giant’s glove, and the side room was the thumb. One glove, many rooms: multi-tenancy.', id: 'Thor pernah bermalam di aula aneh yang punya kamar samping. Paginya ternyata itu sarung tangan raksasa, dan kamar sampingnya si ibu jari. Satu sarung tangan, banyak kamar: multi-tenant.' },
    hint: { en: 'West of the road: five lit doors, one very large hand.', id: 'Di barat jalan: lima pintu menyala, satu tangan yang sangat besar.' },
    lead: { en: 'A multi-tenant storefront platform: one codebase powers every store.', id: 'Platform storefront multi-tenant: satu codebase menjalankan semua toko.' },
    body: [{ en: 'Each store keeps its own branding, theme and configuration. New clients launch much faster, and maintenance happens in one place.', id: 'Tiap toko punya branding, tema, dan konfigurasi sendiri. Klien baru bisa rilis jauh lebih cepat, dan perawatan sistem cukup di satu tempat.' }],
    built: 'Next.js, JavaScript, TypeScript', wide: true, size: [1000, 496],
    images: [
      shot('storefront-1', 'Storefront home page with flash deals', 'Beranda storefront dengan flash deal'),
      shot('storefront-2', 'Storefront checkout with delivery map', 'Checkout storefront dengan peta pengiriman'),
      shot('storefront-3', 'Storefront blog page', 'Halaman blog storefront'),
    ],
  },
  {
    id: 'inem', realm: 'jotunheim', kind: 'project', title: 'Mbak Inem',
    relic: { en: 'Mímir’s well', id: 'Sumur Mímir' },
    myth: { en: 'Odin kept Mímir’s head because it remembered everything and gave good advice when spoken to.', id: 'Odin menyimpan kepala Mímir karena ia mengingat segalanya dan memberi nasihat bila diajak bicara.' },
    hint: { en: 'East, where the great root drinks from blue water.', id: 'Di timur, tempat akar besar minum dari air biru.' },
    lead: { en: 'A voice assistant that runs entirely on my Mac.', id: 'Asisten pribadi berbasis suara yang berjalan 100% lokal di Mac.' },
    body: [{ en: 'A local LLM with speech recognition, voice verification and long-term memory, plus tools for files, reminders and apps.', id: 'LLM lokal dengan speech recognition, verifikasi suara, dan memori jangka panjang, ditambah tool untuk file, pengingat, dan aplikasi.' }],
    built: 'Python, local LLM, Whisper',
  },
  {
    id: 'dimata', realm: 'niflheim', kind: 'job', title: 'Mobile Application Developer, intern',
    org: 'Dimata IT Solutions (PT Dimata Sora Jayate)', when: { en: 'May – Jul 2021', id: 'Mei – Jul 2021' }, terms: { en: 'Internship, hybrid', id: 'Magang, hybrid' },
    relic: { en: 'The logbook in the ice', id: 'Logbook dalam es' },
    myth: { en: 'Everything began in Niflheim, when ice met fire. My career began here too, with a logbook app.', id: 'Segalanya bermula di Niflheim, saat es bertemu api. Karier saya juga mulai di sini, dengan aplikasi logbook.' },
    hint: { en: 'Below the frozen wave, one large crystal has something inside.', id: 'Di bawah ombak beku, ada kristal besar yang berisi sesuatu.' },
    lead: { en: 'Built and shipped a ticketing and logbook management system for Android during a three-month internship.', id: 'Membangun dan merilis sistem manajemen ticketing dan logbook untuk Android selama magang tiga bulan.' },
    points: [
      { en: 'Worked with the team to define and design the app’s features.', id: 'Bekerja bersama tim untuk menentukan dan merancang fitur aplikasi.' },
      { en: 'Turned the UI/UX team’s designs into a clean interface.', id: 'Mewujudkan desain tim UI/UX menjadi antarmuka yang rapi.' },
      { en: 'Tested end to end with QA to keep bugs to a minimum.', id: 'Menguji end to end bersama QA untuk menekan bug.' },
    ],
    built: 'Flutter', platforms: 'Android',
  },
  {
    id: 'ticketing', realm: 'muspelheim', kind: 'project', title: 'AI Automation Ticketing',
    relic: { en: 'The five beacons', id: 'Lima suar' },
    myth: { en: 'Beacons passed a message from hill to hill before anyone had to ask. Each stage here lights the next.', id: 'Suar meneruskan pesan dari bukit ke bukit sebelum ada yang perlu bertanya. Tiap tahap di sini menyalakan yang berikutnya.' },
    hint: { en: 'Follow the path to the foot of the volcano. Five fires, one bell.', id: 'Ikuti jalan ke kaki gunung api. Lima api, satu lonceng.' },
    lead: { en: 'One door for every request to the AI Automation team, from every division.', id: 'Satu pintu untuk semua permintaan ke tim AI Automation dari setiap divisi.' },
    body: [{ en: 'Numbered tickets, a status board, automatic emails at each stage, and a morning reminder for tickets past their target.', id: 'Tiket bernomor, papan status, email otomatis di setiap tahap, dan pengingat pagi untuk tiket yang lewat target.' }],
    built: 'Google Apps Script, Google Sheets',
  },
  {
    id: 'mtwin', realm: 'helheim', kind: 'project', title: 'm-TWIN',
    relic: { en: 'The barrow of paperwork', id: 'Makam berkas kertas' },
    myth: { en: 'What is finished goes to Hel. Here lie the leave form, the attendance sheet and the signature you had to chase.', id: 'Yang sudah usai pergi ke Hel. Di sini terbaring formulir cuti, lembar absen, dan tanda tangan yang harus dikejar.' },
    hint: { en: 'Cross the bridge, pass the gate, then go right. Follow the loose sheets.', id: 'Seberangi jembatan, lewati gerbang, lalu ke kanan. Ikuti kertas yang berserakan.' },
    lead: { en: 'A workplace app for internal processes: deliveries, attendance and leave.', id: 'Aplikasi produktivitas kerja untuk proses bisnis internal: pengiriman, absensi, dan cuti.' },
    body: [{ en: 'People sign in with several accounts across one or more tenants, with features set per tenant. The app is fully multilingual.', id: 'Mendukung banyak akun lintas tenant dengan fitur per tenant, dan sepenuhnya multibahasa.' }],
    built: 'Flutter, GetX, Clean Architecture', platforms: 'Google Play, App Store',
    images: [
      shot('mtwin-1', 'm-TWIN home screen', 'Layar utama m-TWIN'),
      shot('mtwin-2', 'm-TWIN attendance screen with clock in', 'Layar absensi m-TWIN dengan clock in'),
      shot('mtwin-3', 'm-TWIN approval requests', 'Daftar permintaan persetujuan m-TWIN'),
    ],
  },
];

export const findsIn = (r: RealmId) => finds.filter((f) => f.realm === r);

/** Epitaphs floating over the named graves in Helheim. */
export const epitaphs: Record<string, Text> = {
  leave: { en: 'Leave form, in triplicate', id: 'Formulir cuti, rangkap tiga' },
  reimburse: { en: 'The envelope of receipts', id: 'Amplop berisi struk' },
  attendance: { en: 'Attendance sheet, page 48', id: 'Lembar absen, halaman 48' },
  approval: { en: 'Waiting for a signature', id: 'Menunggu tanda tangan' },
};

/** What the people of the nine realms say when you walk up to them. The keys are the `say` names in blender/realms. */
export const says: Record<string, Text> = {
  // Midgard
  m_fisher: { en: 'Nothing yet. The big one out there keeps scaring them off.', id: 'Belum dapat. Yang besar di laut itu selalu mengusir ikannya.' },
  m_weaver: { en: 'That red cloak? I wove it. The white things in your ears I cannot explain.', id: 'Jubah merah itu? Tenunanku. Benda putih di telingamu, aku tak tahu.' },
  m_farmer: { en: 'The stone with the red runes says who you are. Everyone here can read it.', id: 'Batu dengan rune merah itu bercerita siapa kamu. Semua orang di sini bisa membacanya.' },
  m_merchant: { en: 'When the horn sounds, the whole village meets in the stone ring.', id: 'Kalau terompet berbunyi, seluruh desa berkumpul di lingkaran batu.' },
  m_child: { en: 'Can your raven talk? Mine only eats.', id: 'Gagakmu bisa bicara? Punyaku cuma makan.' },
  // Asgard
  a_gate: { en: 'You crossed Bifröst on foot? Most people arrive on a horse.', id: 'Kamu menyeberangi Bifröst jalan kaki? Biasanya orang datang naik kuda.' },
  a_valkyrie: { en: 'They fight all day and feast all night. I only carry the list.', id: 'Mereka bertarung seharian dan berpesta semalaman. Aku cuma pegang daftarnya.' },
  a_drinker: { en: 'The mead never runs out. It comes from a goat. Don’t ask.', id: 'Mead di sini tak pernah habis. Asalnya dari kambing. Jangan ditanya.' },
  a_goat: { en: 'One of Thor’s goats. Eaten for supper, alive again by breakfast.', id: 'Salah satu kambing Thor. Dimakan malam ini, hidup lagi besok pagi.' },
  a_odin: { en: 'From here I see all nine worlds at once. One eye is enough.', id: 'Dari sini kulihat sembilan alam sekaligus. Satu mata saja sudah cukup.' },
  a_idun: { en: 'One apple a day keeps the gods young. Hands off the basket.', id: 'Satu apel sehari membuat para dewa awet muda. Jangan sentuh keranjangnya.' },
  // Vanaheim
  v_merchant: { en: 'Everything at the harbour is waiting for someone to press order.', id: 'Semua barang di pelabuhan tinggal menunggu ada yang memesan.' },
  v_weaver: { en: 'Take the steps up the hill. The boar at the top is made of gold.', id: 'Naiklah lewat tangga bukit. Babi hutan di puncaknya dari emas.' },
  v_fisher: { en: 'Njörðr promised calm water. He never said anything about fish.', id: 'Njörðr menjanjikan air tenang. Soal ikan, ia tak bilang apa-apa.' },
  v_harvester: { en: 'Cut the gold rows, leave the green ones. Easy to remember.', id: 'Yang emas dipotong, yang hijau dibiarkan. Gampang diingat.' },
  v_farmer: { en: 'The press runs from dawn. Skip the queue and order ahead.', id: 'Alat perasnya jalan sejak subuh. Pesan dulu supaya tak antre.' },
  v_boar: { en: 'This one digs up everything. The golden one is better behaved.', id: 'Yang ini suka membongkar apa saja. Yang emas lebih sopan.' },
  // Alfheim
  l_elf: { en: 'Flowers say what people are too shy to write.', id: 'Bunga menyampaikan apa yang orang malu menulisnya.' },
  l_dancer: { en: 'We started this dance before the pavilion was built.', id: 'Tarian ini sudah mulai sebelum paviliunnya dibangun.' },
  l_reader: { en: 'Hold the light still and the pillars tell you their name.', id: 'Tahan cahayanya, dan pilar-pilar itu akan menyebut namanya.' },
  l_child: { en: 'Race you to the arch!', id: 'Ayo balapan sampai gapura!' },
  l_deer: { en: 'It lets you come close, as long as you walk.', id: 'Ia membiarkanmu mendekat, asal kamu berjalan pelan.' },
  // Jotunheim
  j_giant: { en: 'Small one. Mind my feet.', id: 'Hai, mungil. Awas kakiku.' },
  j_thor: { en: 'A fine hall, five doors, all lit. Strange that it smells of leather.', id: 'Aula bagus, lima pintu, semuanya menyala. Anehnya, baunya seperti kulit.' },
  j_skadi: { en: 'Ask the head in the well. It remembers more than all of us.', id: 'Tanya saja kepala di sumur itu. Ingatannya melebihi kita semua.' },
  // Svartalfheim
  s_guide: { en: 'Mind the edge. The orange part is not a carpet.', id: 'Hati-hati tepinya. Yang oranye itu bukan karpet.' },
  s_smith: { en: 'More than three years on that anchor, and it still holds.', id: 'Tiga tahun lebih menempa jangkar itu, dan sampai kini masih kuat.' },
  s_smith2: { en: 'Pick the right tool first. Then hit it.', id: 'Pilih dulu alat yang tepat. Baru dipukul.' },
  s_miner: { en: 'Mjölnir’s handle came out short. Nobody has complained since.', id: 'Gagang Mjölnir jadinya kependekan. Sejak itu tak ada yang protes.' },
  // Niflheim
  n_camp: { en: 'Sit down, the fire is real. Careers have started in colder places.', id: 'Duduklah, apinya sungguhan. Karier pernah dimulai di tempat yang lebih dingin.' },
  n_cow: { en: 'Auðhumla. She licked the first god out of the ice. It took three days.', id: 'Auðhumla. Ia menjilati es sampai dewa pertama muncul. Butuh tiga hari.' },
  n_skadi: { en: 'There is a book in the largest crystal, below the frozen wave.', id: 'Ada buku di dalam kristal terbesar, di bawah ombak beku.' },
  // Muspelheim
  u_lost: { en: 'I came to light one torch. This seems like too much.', id: 'Aku ke sini cuma mau menyalakan satu obor. Ini berlebihan.' },
  u_watch: { en: 'One request, one fire. When it moves on, the next one lights.', id: 'Satu permintaan, satu api. Kalau sudah lanjut, yang berikutnya menyala.' },
  u_sword: { en: 'Surtr’s sword. He is late for the end of the world.', id: 'Pedang Surtr. Pemiliknya terlambat ke akhir dunia.' },
  // Helheim
  h_modgud: { en: 'Five troops of the dead crossed yesterday, and the bridge rang less than under you.', id: 'Kemarin lima pasukan arwah lewat, dan jembatan ini tak seberisik saat kamu menyeberang.' },
  h_shade: { en: 'I was a carbon copy.', id: 'Dulu aku kertas karbon.' },
  h_shade2: { en: 'Still waiting for the third signature.', id: 'Masih menunggu tanda tangan ketiga.' },
  h_clerk: { en: 'I filed attendance by hand for forty years. Now a phone does it.', id: 'Empat puluh tahun aku mencatat absensi dengan tangan. Sekarang cukup pakai HP.' },
};

export const ui = {
  intro: {
    en: 'This is me, as a Viking. Walk me through nine realms and find what is hidden there: my work, my projects, and the story behind them.',
    id: 'Ini saya, versi Viking. Ajak saya menjelajahi sembilan alam dan temukan yang tersembunyi: pengalaman kerja, project, dan cerita di baliknya.',
  },
  start: { en: 'Enter Midgard', id: 'Masuk ke Midgard' },
  resume: { en: 'Enter {r}', id: 'Masuk ke {r}' },
  list: { en: 'Read it as a list', id: 'Baca sebagai daftar' },
  pick: { en: 'or pick any realm on the tree', id: 'atau pilih alam mana pun di pohon' },
  saga: { en: 'All work', id: 'Semua karya' },
  contact: { en: 'Contact', id: 'Kontak' },
  tree: { en: 'World tree', id: 'Pohon dunia' },
  sound: { en: 'Sound', id: 'Suara' },
  soundOn: { en: 'Turn sound on', id: 'Nyalakan suara' },
  soundOff: { en: 'Turn sound off', id: 'Matikan suara' },
  lang: { en: 'Ganti ke bahasa Indonesia', id: 'Switch to English' },
  found: { en: '{n} of {m} found', id: '{n} dari {m} ditemukan' },
  hint: { en: 'Ask Huginn the raven', id: 'Tanya Huginn si gagak' },
  look: { en: 'Look closer', id: 'Lihat lebih dekat' },
  again: { en: 'Read again', id: 'Baca lagi' },
  close: { en: 'Walk on', id: 'Lanjut jalan' },
  closeX: { en: 'Close', id: 'Tutup' },
  next: { en: 'Next realm: {r}', id: 'Alam berikutnya: {r}' },
  enter: { en: 'Go to {r}', id: 'Masuk ke {r}' },
  builtWith: { en: 'Built with', id: 'Dibuat dengan' },
  on: { en: 'Available on', id: 'Tersedia di' },
  platforms: { en: 'Platforms', id: 'Platform' },
  newFind: { en: 'Found: {t}', id: 'Ditemukan: {t}' },
  allHere: { en: 'Everything here is found.', id: 'Semua di sini sudah ditemukan.' },
  allDone: { en: 'You found everything. Odin now knows Awen as well as anyone.', id: 'Semuanya sudah kamu temukan. Odin kini mengenal Awen sebaik siapa pun.' },
  moveDesk: { en: 'Click where you want to go, or walk with W A S D. Hold Shift to run, press Space to jump, drag to look around. The gate of light, or N, takes you to the next realm.', id: 'Klik tempat yang ingin dituju, atau jalan dengan W A S D. Tahan Shift untuk lari, tekan Spasi untuk lompat, geser untuk melihat sekeliling. Gerbang cahaya, atau N, membawamu ke alam berikutnya.' },
  moveTouch: { en: 'Tap where you want to go. Drag to look around.', id: 'Ketuk tempat yang ingin dituju. Geser untuk melihat sekeliling.' },
  loading: { en: 'Crossing into {r}', id: 'Menyeberang ke {r}' },
  loadFail: { en: 'This realm didn’t load. Check your connection and try again.', id: 'Alam ini gagal dimuat. Periksa koneksi lalu coba lagi.' },
  retry: { en: 'Try again', id: 'Coba lagi' },
  noGl: { en: 'Your browser can’t show the 3D world, so here is everything as a list.', id: 'Browser ini tidak bisa menampilkan dunia 3D, jadi ini semuanya dalam bentuk daftar.' },
  sagaTitle: { en: 'Everything, in order', id: 'Semuanya, berurutan' },
  work: { en: 'Work experience', id: 'Pengalaman kerja' },
  projects: { en: 'Projects', id: 'Project' },
  tools: { en: 'Toolkit', id: 'Toolkit' },
  hiddenIn: { en: 'Hidden in {r}', id: 'Tersembunyi di {r}' },
  fly: { en: 'Go there', id: 'Pergi ke sana' },
  contactTitle: { en: 'Send word', id: 'Kirim pesan' },
  contactLead: {
    en: 'Ratatoskr, the squirrel, runs messages up and down the world tree. Email is faster.',
    id: 'Tupai Ratatoskr membawa pesan naik turun pohon dunia. Email lebih cepat.',
  },
  open: { en: 'Open to front-end development opportunities across web and mobile.', id: 'Terbuka untuk peluang front-end development, web maupun mobile.' },
  copy: { en: 'Copy', id: 'Salin' },
  copied: { en: 'Copied', id: 'Tersalin' },
  email: { en: 'Email', id: 'Email' },
  phone: { en: 'Phone', id: 'Telepon' },
  messenger: { en: 'Ratatoskr, the messenger', id: 'Ratatoskr, si pembawa pesan' },
  gotIt: { en: 'Got it', id: 'Mengerti' },
  prevShot: { en: 'Previous screenshot', id: 'Screenshot sebelumnya' },
  nextShot: { en: 'Next screenshot', id: 'Screenshot berikutnya' },
  restart: { en: 'Forget my finds', id: 'Hapus temuan saya' },
  world: { en: 'The nine realms on the world tree', id: 'Sembilan alam di pohon dunia' },
} satisfies Record<string, Text>;

export type UiKey = keyof typeof ui;
