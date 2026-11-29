Name:           iso-tool
Version:        1.0.0
Release:        1%{?dist}
Summary:        Interactive ISO downloader, USB writer and VM creator
License:        MIT
URL:            https://github.com/BENDER35/sc_usb_maq_win_lin
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch
Requires:       python3 >= 3.8

%description
Cross-platform command line tool to download official Windows and Linux ISOs,
write them to a USB drive and create VirtualBox or QEMU virtual machines,
optionally compressed as ZIP. Documentation is included in Spanish, English
and Asturian.

%prep
%setup -q

%build

%install
mkdir -p %{buildroot}%{_bindir}
mkdir -p %{buildroot}%{_datadir}/doc/%{name}
install -m 0755 iso_tool.py %{buildroot}%{_bindir}/%{name}
install -m 0644 README.md README.en.md README.ast.md \
    GUIA_DIDACTICA.md GUIA_DIDACTICA.en.md GUIA_DIDACTICA.ast.md \
    CHANGELOG.md %{buildroot}%{_datadir}/doc/%{name}/

%files
%license LICENSE
%{_bindir}/%{name}
%{_datadir}/doc/%{name}

%changelog
* Sun Nov 29 2026 BENDER35 <grandrodri3@gmail.com> - 1.0.0-1
- Initial release
