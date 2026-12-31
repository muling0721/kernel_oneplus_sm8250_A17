# kernel_oneplus_sm8250_A17

Linux **4.19.325** kernel for **OnePlus 9R (lemonades, SM8250)** running the **HyperOS 4 / Android 17 (A17)** port.

| Item | Details |
| --- | --- |
| Device | OnePlus 9R (`lemonades`), Qualcomm SM8250 (Snapdragon 870) |
| Kernel version | Linux 4.19.325 (`4.19.325-perf+` family) |
| Upstream source | [`LineageOS/android_kernel_oneplus_sm8250`](https://github.com/LineageOS/android_kernel_oneplus_sm8250), branch `lineage-24.0` |
| Upstream base commit | [`592f8d58a29f3691ea332d493806ff58c3075501`](https://github.com/LineageOS/android_kernel_oneplus_sm8250/commit/592f8d58a29f3691ea332d493806ff58c3075501) (`lineage-24.0`) |
| Primary defconfig | `arch/arm64/configs/vendor/wcedla_a17_defconfig` (`wcedla_a17_defconfig`) |
| Secondary defconfig | `arch/arm64/configs/vendor/le2100_stock_defconfig` (stock comparison in CI) |
| Toolchain | Clang r416183b (LLVM=1, LLVM_IAS=1), from [`LineageOS/android_prebuilts_clang_kernel_linux-x86_clang-r416183b`](https://github.com/LineageOS/android_prebuilts_clang_kernel_linux-x86_clang-r416183b) (`lineage-20.0`) |
| License | **GPL-2.0 WITH Linux-syscall-note** (see [`COPYING`](COPYING) and [`LICENSES/`](LICENSES/)) |

## Upstream & Credits

- Base kernel tree: [LineageOS/android_kernel_oneplus_sm8250](https://github.com/LineageOS/android_kernel_oneplus_sm8250) `lineage-24.0` @ `592f8d58a`, which carries the OnePlus SM8250 (kona) 4.19 kernel sources and LineageOS device/kernel work.
- Toolchain prebuilt: LineageOS Clang r416183b.
- Original Linux kernel documentation and guidelines are still in-tree: see `Documentation/admin-guide/README.rst`, `Documentation/process/`, and the original plain-text `README` file.

## Branches

| Branch | Purpose | Key differences |
| --- | --- | --- |
| `main` | HyperOS 4 / A17 bring-up baseline | BPF uname spoof, F2FS compression, RMNET_PERF/RMNET_SHS built-in, plain-text pstore, **SELinux forced Permissive** during bring-up (`sel_write_enforce` ignores `setenforce 1`, commit `c83bc2585`). Use for debugging only. |
| `enforcing-muling` | Production **SELinux Enforcing** + MuLing branding | Reverts the forced-permissive lock (`c4cbf87f5`) to restore standard SELinux Enforcing; brands kernel banner as `4.19.325-MuLing-perf+` (`@MuLing`); pins module `VERMAGIC_STRING` to stock `4.19.325-cip137-st21-perf+` so stock vendor `.ko` modules stay loadable (`3299fd4f0`). |

### Kernel banner on `enforcing-muling`

```text
Linux version 4.19.325-MuLing-perf+ (@MuLing) (...) #1-<UTC build timestamp> SMP PREEMPT ...
```

- `UTS_RELEASE` / `KERNELRELEASE` = `4.19.325-MuLing-perf+`, build host `MuLing`, compiler tag empty -> `(@MuLing)`.
- `include/linux/vermagic.h` pins `VERMAGIC_STRING` to `4.19.325-cip137-st21-perf+` so vendor `.ko` modules built against the stock baseline do not fail vermagic checks.

## Main Kernel Features & Changes

- **Targeted uname spoof (`kernel/sys.c`)**: reports `5.15.148` release only to BPF-related userspace (`bpfloader`, `netbpfload`, `netd`, `uprobes` stats BPF) so Android 17 BPF loader checks pass without globally changing the kernel version.
- **F2FS compression**: `CONFIG_F2FS_FS_COMPRESSION` enabled with LZO / LZ4 / LZ4HC / ZSTD and `CONFIG_CRYPTO_ZSTD` (`arch/arm64/configs/vendor/oplus.config` / `wcedla_a17_defconfig`).
- **Networking**: `RMNET_PERF` / `RMNET_SHS` built in-kernel (`=y`) in `wcedla_a17_defconfig`.
- **Plain-text pstore for reliable panic logs** (commit `3ca4120f3`):
  - Disables pstore compression (`# CONFIG_PSTORE_COMPRESS is not set`), avoiding ramoops decompression failures after hard power loss / memory decay.
  - Panic warm reboot after 5 seconds (`kernel.panic=5`) instead of hanging forever.
  - Drops `unbuffered` on the kona ramoops DT node so buffered console records survive.
- **SELinux**:
  - `main`: `CONFIG_SECURITY_SELINUX=y`, but `sel_write_enforce` forcibly keeps Permissive for bring-up debugging.
  - `enforcing-muling`: standard SELinux behavior restored (`sel_write_enforce` handles `setenforce 1` normally).
- **Display / DTB CI**: builds `Image` plus `dtbs` (`kona` dtb and OnePlus `lemonades` dtbo overlay); `BUILD_ARM64_DT_OVERLAY` enabled in `wcedla_a17_defconfig`.

## Cloud Build (GitHub Actions)

Workflow: [`.github/workflows/build.yml`](.github/workflows/build.yml)

- Triggers: push to `main` (and `enforcing-muling` on that branch's workflow) or manual `workflow_dispatch`.
- Matrix configs: `wcedla` (`vendor/wcedla_a17_defconfig`) and `stock` (`vendor/le2100_stock_defconfig`).
- Uploaded artifacts: `kernel_oneplus_sm8250_A17-Image-wcedla` and `kernel_oneplus_sm8250_A17-Image-stock` (each includes `Image`, `System.map`, `kernel.config`, `dtb/` and `sha256sum.txt`).

## Local Build

Prerequisites: Linux host with `flex bison bc cpio libssl-dev libelf-dev rsync lz4 xz-utils python3 perl`, plus Clang r416183b in `PATH`.

```bash
export PATH=/path/to/clang-r416183b/bin:$PATH

# Configure
make O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC=clang LD=ld.lld   CLANG_TRIPLE=aarch64-linux-gnu-   vendor/wcedla_a17_defconfig

# Build Image (+ dtbs)
make -j"$(nproc)" O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC=clang LD=ld.lld   CLANG_TRIPLE=aarch64-linux-gnu-   KCFLAGS="-Wno-error=unknown-warning-option"   Image

make -j"$(nproc)" O=out ARCH=arm64 LLVM=1 LLVM_IAS=1 CC=clang LD=ld.lld   CLANG_TRIPLE=aarch64-linux-gnu-   KCFLAGS="-Wno-error=unknown-warning-option"   dtbs
```

Output kernel image: `out/arch/arm64/boot/Image`.

## HyperOS 4 Port Notes (5-Partition Layout)

This kernel is used with a strict **5-partition** HyperOS 4 super layout (`system`, `system_ext`, `product`, `vendor`, `odm` — **no `my_*` partitions**). When running with AVB verification disabled (`vbmeta` / `vbmeta_system` flags `3`), keep the matching fstab and pstore settings consistent with your boot image ramdisk.

## Flashing & Debugging Caution

- Always back up your working `boot.img` before flashing a new kernel, and make sure you can reach `fastboot` (and/or have a recovery path) in case of a bootloop.
- Use `main` for bring-up debugging where SELinux Permissive is forced; use `enforcing-muling` when testing real SELinux Enforcing behavior.
- With plain-text pstore, crash logs can be read from `/sys/fs/pstore/` after a kernel panic warm reboot (root required).

## License

The Linux kernel is licensed under **GPL-2.0 WITH Linux-syscall-note**:

- License terms: [`LICENSES/preferred/GPL-2.0`](LICENSES/preferred/GPL-2.0)
- Syscall exception: [`LICENSES/exceptions/Linux-syscall-note`](LICENSES/exceptions/Linux-syscall-note)
- Summary & SPDX reference: [`COPYING`](COPYING) and `Documentation/process/license-rules.rst`

Note: GitHub's automatic license detector reports this kernel-style `COPYING` (an SPDX pointer file rather than the full GPL text) as `Other / NOASSERTION`; the actual kernel license is **GPL-2.0 WITH Linux-syscall-note** as stated above.

---

### 中文说明摘要

本仓库是一加 9R（`lemonades`，SM8250）适配 HyperOS 4 / Android 17 的 4.19.325 内核源码。

- **上游**：`LineageOS/android_kernel_oneplus_sm8250` 的 `lineage-24.0` 分支，基线提交 `592f8d58a`。
- **开源协议**：GPL-2.0 WITH Linux-syscall-note（见 `COPYING` 与 `LICENSES/`）。
- **分支选择**：`main` 仍带 SELinux 强锁 Permissive，仅用于 bring-up 调试；日常使用和 Enforcing 测试请用 **`enforcing-muling`**（已恢复标准 SELinux Enforcing，内核标识 `4.19.325-MuLing-perf+ (@MuLing)`，并将模块 vermagic 锁定为原厂 `4.19.325-cip137-st21-perf+` 以兼容 vendor `.ko`）。
- **调试特性**：纯文本不压缩 pstore + panic 5 秒热重启，死机热重启后可在 `/sys/fs/pstore/` 读取完整日志。
