# kernel_oneplus_sm8250_A17

Linux 4.19.325 kernel for OnePlus 9R (`lemonades`, SM8250) on HyperOS 4 / Android 17.

## Upstream & References

- Base source: [LineageOS/android_kernel_oneplus_sm8250](https://github.com/LineageOS/android_kernel_oneplus_sm8250) (`lineage-24.0` branch, base commit [`592f8d58a`](https://github.com/LineageOS/android_kernel_oneplus_sm8250/commit/592f8d58a29f3691ea332d493806ff58c3075501)).
- Partial reference: parts of the configuration and related changes reference [wcedla/android_kernel_oneplus_sm8250_los](https://github.com/wcedla/android_kernel_oneplus_sm8250_los) (`lineage-22.1` branch).

## Branches

- `main` — development / bring-up branch
- `enforcing-muling` — SELinux Enforcing build branch

## Build

### GitHub Actions

See [`.github/workflows/build.yml`](.github/workflows/build.yml). Pushes to build branches or manual workflow dispatch build `Image` with `muling_a17_defconfig` (and `le2100_stock_defconfig`) using Clang r416183b.

### Local build

Requires Clang r416183b (`LLVM=1 LLVM_IAS=1`):

```bash
make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC=clang LD=ld.lld \
  CLANG_TRIPLE=aarch64-linux-gnu- vendor/muling_a17_defconfig

make -j"$(nproc)" O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC=clang LD=ld.lld \
  CLANG_TRIPLE=aarch64-linux-gnu- Image
```

Output: `out/arch/arm64/boot/Image`.

## License

Licensed under **GPL-2.0 WITH Linux-syscall-note**, as stated in [`COPYING`](COPYING) and [`LICENSES/`](LICENSES/):

- [`LICENSES/preferred/GPL-2.0`](LICENSES/preferred/GPL-2.0)
- [`LICENSES/exceptions/Linux-syscall-note`](LICENSES/exceptions/Linux-syscall-note)

See `Documentation/process/license-rules.rst` for kernel licensing details.
