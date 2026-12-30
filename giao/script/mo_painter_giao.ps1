# Mo mot cua so Painter rieng cho cay giao (cong 60055). Khong dung toi cua so dang mo khac. Them -Mo de mo san Giao.spp.
param([switch]$Mo)
$env:SUBSTANCE_PAINTER_PLUGINS_PATH = "$PSScriptRoot\..\painter\cong"
$exe = if ($env:DVK_PAINTER) { $env:DVK_PAINTER } else { "C:\Program Files\Adobe\Adobe Substance 3D Painter\Adobe Substance 3D Painter.exe" }
$p = if ($Mo) { Start-Process $exe -ArgumentList "`"$PSScriptRoot\..\painter\Giao.spp`"" -PassThru } else { Start-Process $exe -PassThru }
$p.Id
