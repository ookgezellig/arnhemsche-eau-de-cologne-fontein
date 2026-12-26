# Leest met de tekstherkenning van Windows (Nederlands) welke woorden er op een beeld staan en waar. Schrijft per beeld een json-bestand.
param([string]$In, [string]$Uit)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[void][Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
[void][Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType = WindowsRuntime]
[void][Windows.Storage.StorageFile, Windows.Foundation, ContentType = WindowsRuntime]
$maak = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Wait-Op($op, $soort) { $t = $maak.MakeGenericMethod($soort).Invoke($null, @($op)); [void]$t.Wait(-1); $t.Result }
$motor = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language, Windows.Globalization, ContentType = WindowsRuntime]::new('nl-NL'))
foreach ($f in Get-ChildItem $In -Filter *.png) {
  $s = Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName)) ([Windows.Storage.StorageFile])
  $r = Wait-Op ($s.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
  $d = Wait-Op ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($r)) ([Windows.Graphics.Imaging.BitmapDecoder])
  $b = Wait-Op ($d.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
  $o = Wait-Op ($motor.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult])
  $w = foreach ($l in $o.Lines) { foreach ($x in $l.Words) { , @($x.Text, [int]$x.BoundingRect.X, [int]$x.BoundingRect.Y, [int]$x.BoundingRect.Width, [int]$x.BoundingRect.Height) } }
  [IO.File]::WriteAllText((Join-Path $Uit ($f.BaseName + '.json')), (ConvertTo-Json @{ hoek = $o.TextAngle; woorden = @($w) } -Depth 4 -Compress), (New-Object Text.UTF8Encoding $false))
  $r.Dispose()
}
