# Kebenaran Klaim UI yang Terbantah

Tanggal: 2026-12-11. Diuji di Studio live via Rustudio, viewport 859×273 (Android), GuiInset Y = 58.

## Klaim yang sebelumnya ditulis di standar kita

> "interactive UI uses `ScreenInsets = CoreUISafeInsets`; nothing critical under the notch or the top
> bar" (`standards/ui-ux-standards.md`, `references/ui/current-api.md`)

## Hasil pengukuran

| Konfigurasi | AbsolutePosition.Y TopBar | Melewati top bar (inset 58)? |
|---|---|---|
| `IgnoreGuiInset=false`, `ScreenInsets=CoreUISafeInsets` | 8 | **TIDAK** |
| `IgnoreGuiInset=true`, `ScreenInsets=CoreUISafeInsets` | −50 | **TIDAK** |
| `IgnoreGuiInset=true`, `ScreenInsets=DeviceSafeInsets` | −50 | **TIDAK** |

**Kesimpulan: `ScreenInsets` tidak menggeser konten di build engine ini.** UI yang hanya mengandalkan
`ScreenInsets` akan tertutup tombol Roblox. Kami tidak bisa memastikan ini perilaku semua versi
engine — yang bisa dipastikan: build yang diuji mengabaikannya.

## Perbaikan yang terbukti

```luau
local GuiService = game:GetService("GuiService")
local inset = GuiService:GetGuiInset()
root.UIPadding.PaddingTop = UDim.new(0, inset.Y + 8)
```

| Metrik | Nilai setelah perbaikan |
|---|---|
| TopBar AbsolutePosition.Y | 66 |
| Jarak di atas inset | 8 px (pas) |
| Melewati top bar | ya |
| Tombol Shop | 180×56 px (≥ 44 target) |
| ActionBar dalam viewport | ya |

Catatan: `GuiService.TopbarInset` dibaca di dalam `run_luau` mengembalikan nil, sedangkan
`GuiService:GetGuiInset()` mengembalikan `Vector2(0, 58)` — pakai yang kedua.

## Yang harus diubah di skill

- `standards/ui-ux-standards.md`: ganti aturan "Safe areas" → padding eksplisit dari
  `GuiService:GetGuiInset()`, dengan `ScreenInsets` sebagai tambahan, bukan solusi.
- `references/ui/current-api.md`: beri catatan hasil pengukuran + tanggal.
