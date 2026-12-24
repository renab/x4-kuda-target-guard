param([Parameter(Mandatory)][string]$Libraries)
$ErrorActionPreference='Stop'
$name='renab_kuda_target_guard'
$root=Join-Path $PSScriptRoot $name
$rel='da_ku_ai_tweaks/aiscripts/kuertee_aait_interrupts.xml'
$source="D:/SteamLibrary/steamapps/common/X4 Foundations/extensions/$rel"
if((Get-FileHash $source).Hash -ne '22F25F887D58D0D9CF6867384C82623EFE168B971C22B4963730E9B40BB4D400'){throw 'Recheck KUDA source version'}
[xml]$doc=Get-Content $source -Raw
[xml]$patch=Get-Content "$root/extensions/$rel" -Raw
$node=$doc.SelectNodes($patch.diff.add.sel)
if($node.Count -ne 1 -or $patch.diff.add.pos -ne 'before'){throw 'Unexpected selector'}
$point=$node[0]
$original=$doc.OuterXml
$insert=$point.ParentNode.InsertBefore($doc.ImportNode($patch.diff.add.FirstChild,$true),$point)
$schemas=[System.Xml.Schema.XmlSchemaSet]::new()
$schemas.XmlResolver=[System.Xml.XmlUrlResolver]::new()
[void]$schemas.Add($null,(Resolve-Path "$Libraries/aiscripts.xsd").Path)
$schemas.Compile()
$doc.Schemas=$schemas
$doc.Validate($null)
[void]$insert.ParentNode.RemoveChild($insert)
if($doc.OuterXml -cne $original){throw 'Unexpected side effects'}
$zip="$PSScriptRoot/KUDA-Target-Guard-0.01.zip"
Compress-Archive -Path $root -DestinationPath $zip -Force
$z=[IO.Compression.ZipFile]::OpenRead($zip)
try{
 $entries=@($z.Entries|Where-Object Name)
 if($entries.Count -ne 2){throw 'Unexpected files'}
 foreach($file in @('content.xml',"extensions/$rel")){
  $stream=$z.GetEntry("$name/$file").Open()
  try{if((Get-FileHash -InputStream $stream).Hash -ne (Get-FileHash "$root/$file").Hash){throw 'Archive mismatch'}}finally{$stream.Dispose()}
 }
}finally{$z.Dispose()}
Get-FileHash $zip|Select-Object -ExpandProperty Hash
