# Windows' own text recognition (Windows.Media.Ocr), on this computer only: reads every image in a folder and writes
# the recognised lines (with their position) as JSON. Called by unibridge/ocr.py for scanned PDFs. No network.
param([Parameter(Mandatory = $true)][string]$Dir, [Parameter(Mandatory = $true)][string]$Out, [string]$Lang = "el")
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq "AsTask" -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq "IAsyncOperation``1" })[0]
function Wait-Op($op, [Type]$type) {
    $task = $asTask.MakeGenericMethod($type).Invoke($null, @($op))
    [void]$task.Wait(-1)
    return $task.Result
}
[void][Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
[void][Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
[void][Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime]
[void][Windows.Globalization.Language, Windows.Globalization, ContentType = WindowsRuntime]
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new($Lang))
if ($null -eq $engine) { throw "no OCR for language $Lang" }
$pages = @()
foreach ($img in (Get-ChildItem -LiteralPath $Dir -File | Sort-Object Name)) {
    $file = Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($img.FullName)) ([Windows.Storage.StorageFile])
    $stream = Wait-Op ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    try {
        $dec = Wait-Op ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $bmp = Wait-Op ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
        $res = Wait-Op ($engine.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
        $lines = @()
        foreach ($l in $res.Lines) {
            $r = @($l.Words | ForEach-Object { $_.BoundingRect })
            $lines += [ordered]@{ t = $l.Text; x = ($r | Measure-Object -Property X -Minimum).Minimum;
                                  y = ($r | Measure-Object -Property Y -Minimum).Minimum;
                                  h = ($r | Measure-Object -Property Height -Maximum).Maximum }
        }
        $pages += [ordered]@{ name = $img.Name; lines = $lines }
    } catch {
        $pages += [ordered]@{ name = $img.Name; lines = @(); error = $_.Exception.Message }
    } finally { $stream.Dispose() }
}
[IO.File]::WriteAllText($Out, (ConvertTo-Json -InputObject @($pages) -Depth 6 -Compress), [Text.UTF8Encoding]::new($false))
