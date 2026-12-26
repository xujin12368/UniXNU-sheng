/** @file
  EFI_DECOMPRESS_PROTOCOL provider for the sheng firmware volume.

  UniXNURamDiskDxe decodes the UNXNFAT1 payload (1 MiB chunks written by
  TianoCompress -e --uefi) through EFI_DECOMPRESS_PROTOCOL. The Mu-Silicium
  sheng firmware does not ship a provider, so this driver installs one on top
  of UefiDecompressLib.

  SPDX-License-Identifier: BSD-2-Clause-Patent
**/

#include <Uefi.h>
#include <Library/BaseLib.h>
#include <Library/DebugLib.h>
#include <Library/UefiBootServicesTableLib.h>
#include <Library/UefiDecompressLib.h>
#include <Library/UefiDriverEntryPoint.h>
#include <Protocol/Decompress.h>

STATIC
EFI_STATUS
EFIAPI
UniXNUDecompressGetInfo (
  IN  EFI_DECOMPRESS_PROTOCOL  *This,
  IN  VOID                     *Source,
  IN  UINT32                    SourceSize,
  OUT UINT32                   *DestinationSize,
  OUT UINT32                   *ScratchSize
  )
{
  (VOID)This;

  if ((Source == NULL) || (DestinationSize == NULL) || (ScratchSize == NULL) ||
      (SourceSize < sizeof (UINT32)))
  {
    return EFI_INVALID_PARAMETER;
  }

  if (RETURN_ERROR (UefiDecompressGetInfo (Source, SourceSize, DestinationSize, ScratchSize))) {
    return EFI_INVALID_PARAMETER;
  }

  return EFI_SUCCESS;
}

STATIC
EFI_STATUS
EFIAPI
UniXNUDecompressData (
  IN     EFI_DECOMPRESS_PROTOCOL  *This,
  IN     VOID                     *Source,
  IN     UINT32                    SourceSize,
  IN OUT VOID                     *Destination,
  IN     UINT32                    DestinationSize,
  IN OUT VOID                     *Scratch,
  IN     UINT32                    ScratchSize
  )
{
  (VOID)This;
  (VOID)DestinationSize;

  if ((Source == NULL) || (Destination == NULL) || (SourceSize < sizeof (UINT32)) ||
      ((ScratchSize != 0) && (Scratch == NULL)))
  {
    return EFI_INVALID_PARAMETER;
  }

  if (RETURN_ERROR (UefiDecompress (Source, Destination, Scratch))) {
    return EFI_INVALID_PARAMETER;
  }

  return EFI_SUCCESS;
}

STATIC EFI_DECOMPRESS_PROTOCOL  mDecompressProtocol = {
  UniXNUDecompressGetInfo,
  UniXNUDecompressData
};

EFI_STATUS
EFIAPI
UniXNUDecompressEntry (
  IN EFI_HANDLE        ImageHandle,
  IN EFI_SYSTEM_TABLE  *SystemTable
  )
{
  EFI_HANDLE  Handle;
  EFI_STATUS  Status;

  (VOID)ImageHandle;
  (VOID)SystemTable;

  Handle = NULL;
  Status = gBS->InstallMultipleProtocolInterfaces (
                  &Handle,
                  &gEfiDecompressProtocolGuid,
                  &mDecompressProtocol,
                  NULL
                  );
  DEBUG ((DEBUG_ERROR, "UNIXNUDECOMPRESS: EFI_DECOMPRESS_PROTOCOL %r\n", Status));
  return Status;
}
