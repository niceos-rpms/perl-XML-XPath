# RU: Опциональные тесты выключены по умолчанию.
# EN: Optional tests are disabled by default.
%bcond_with optional_tests

Name:           perl-XML-XPath
Version:        1.48
Release:        1%{?dist}
Summary:        XPath parser and evaluator for Perl
Summary(ru):    XPath-парсер и вычислитель для Perl
License:        Artistic-2.0 AND (GPL-1.0-or-later OR Artistic-1.0-Perl)
URL:            https://metacpan.org/release/XML-XPath
Source0:        https://cpan.metacpan.org/authors/id/M/MA/MANWAR/XML-XPath-%{version}.tar.gz

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildArch:      noarch

BuildRequires:  make
BuildRequires:  perl
BuildRequires:  perl(ExtUtils::MakeMaker) >= 6.76
BuildRequires:  perl(Path::Tiny) >= 0.076
BuildRequires:  perl(Test)
BuildRequires:  perl(Test::More)
BuildRequires:  perl(XML::Parser) >= 2.23

%if %{with optional_tests}
BuildRequires:  perl(CPAN::Meta)
BuildRequires:  perl(Test::CPAN::Meta)
BuildRequires:  perl(Test::CPAN::Meta::JSON)
BuildRequires:  perl(Test::LeakTrace)
%endif

Requires:       perl(XML::Parser) >= 2.23

# RU: Исключаем автогенерируемые зависимости без нужных версий/служебные артефакты.
# EN: Exclude auto-generated deps without proper versions / helper artifacts.
%global         __requires_exclude %{?__requires_exclude:%__requires_exclude|}^perl\\(XML::Parser\\)$
%global         __requires_exclude %{__requires_exclude}|^perl\\(-norequire\\)
%if %{without optional_tests}
%global         __requires_exclude %{__requires_exclude}|^perl\\(Test::LeakTrace\\)
%endif

%{?perl_default_filter}

%description
This module aims to comply exactly with the XPath specification while allowing extensions to be added in the form of functions. Modules such as XSLT and XPointer may need this as they support functionality beyond XPath.

%description -l ru
Модуль стремится точно соответствовать спецификации XPath, при этом позволяя добавлять расширения в виде функций. Это полезно, например, для XSLT и XPointer, которым требуется функциональность сверх базового XPath.

%package        tests
Summary:        Tests for %{name}
Summary(ru):    Тесты для %{name}
Requires:       %{name} = %{version}-%{release}
Requires:       perl(Test::Harness)

%description tests
Tests from %{name}. Execute them with "%{_libexecdir}/%{name}/test".

%description -l ru tests
Тесты из %{name}. Запускайте их командой "%{_libexecdir}/%{name}/test".

%prep
%autosetup -n XML-XPath-%{version}

# RU: Помогаем генераторам распознать perl-скрипты в тестах.
# EN: Help generators recognize Perl scripts in tests.
for F in t/*.t; do
    %{__perl} -i -MConfig -ple 'print $Config{startperl} if $. == 1 && !s{\A#!.*perl\b}{$Config{startperl}}' "$F"
    chmod +x "$F"
done

%build
PERL_MM_USE_DEFAULT=1 \
%{__perl} Makefile.PL \
    INSTALLDIRS=vendor \
    NO_PACKLIST=1 \
    NO_PERLLOCAL=1
%make_build

%install
%make_install

%perl_process_packlist
find %{buildroot} -type f -name '*.bs' -size 0 -delete
%perl_gen_filelist

# RU: man1-алиас на XML::XPath.
# EN: man1 alias for XML::XPath.
install -d %{buildroot}%{_mandir}/man1
cat > %{buildroot}%{_mandir}/man1/xpath.1 <<'EOF'
.so man3/XML::XPath.3pm
EOF

# RU: Устанавливаем тесты (в отдельный подпакет).
# EN: Install tests (as a separate subpackage).
install -d %{buildroot}%{_libexecdir}/%{name}
cp -a examples t %{buildroot}%{_libexecdir}/%{name}/
rm -f %{buildroot}%{_libexecdir}/%{name}/t/00load.t
rm -f %{buildroot}%{_libexecdir}/%{name}/t/manifest.t
rm -f %{buildroot}%{_libexecdir}/%{name}/t/meta-*.t

cat > %{buildroot}%{_libexecdir}/%{name}/test <<'EOF'
#!/bin/sh
set -e
tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT
cp -a "%{_libexecdir}/%{name}/t" "%{_libexecdir}/%{name}/examples" "$tmpdir"/ 2>/dev/null || :
cd "$tmpdir" && exec prove -I . -j "$(getconf _NPROCESSORS_ONLN)" t
EOF
chmod +x %{buildroot}%{_libexecdir}/%{name}/test

%{_fixperms} -c %{buildroot}

%check
export HARNESS_OPTIONS=j$(perl -e 'if ($ARGV[0] =~ /.*-j([0-9][0-9]*).*/) {print $1} else {print 1}' -- '%{?_smp_mflags}')
%make_build test

%files -f %{name}.files
%license LICENSE
%doc Changes README TODO

%files tests
%{_libexecdir}/%{name}

%changelog
* Tue Jan 20 2026 NiceOS Team <niceos@ncsgp.ru> - 1.48-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
