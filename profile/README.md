<p align="center">
  <picture>
    <source srcset="https://raw.githubusercontent.com/libtmux/.github/main/assets/logo.svg" type="image/svg+xml">
    <img src="https://raw.githubusercontent.com/libtmux/.github/main/assets/logo.png" width="96" height="96" alt="libtmux">
  </picture>
</p>

# libtmux

`libtmux` provides typed client libraries for
[tmux](https://github.com/tmux/tmux),
[`tmuxp`](https://github.com/tmux-python/tmuxp)-compatible workspace loaders,
and Model Context Protocol (MCP) servers across languages, verified against
real tmux servers. Installation guides, examples, and cross-linked API
references are published together at [libtmux.org](https://libtmux.org/).

## Languages

| Language | Repository | Registry | Products | Documentation |
| --- | --- | --- | --- | --- |
| Python | [tmux-python/libtmux](https://github.com/tmux-python/libtmux), [tmuxp](https://github.com/tmux-python/tmuxp), [libtmux-mcp](https://github.com/tmux-python/libtmux-mcp) | [PyPI](https://pypi.org/project/libtmux/) ([tmuxp](https://pypi.org/project/tmuxp/), [libtmux-mcp](https://pypi.org/project/libtmux-mcp/)) | Library, Workspace, MCP | [libtmux.org/py/](https://libtmux.org/py/) |
| Rust | [libtmux/libtmux-rs](https://github.com/libtmux/libtmux-rs) | [crates.io](https://crates.io/crates/libtmux) | Library, Workspace, MCP | [libtmux.org/rs/](https://libtmux.org/rs/) |
| Go | [libtmux/libtmux-go](https://github.com/libtmux/libtmux-go) | [pkg.go.dev](https://pkg.go.dev/github.com/libtmux/libtmux-go/tmux) | Library, Workspace, MCP | [libtmux.org/go/](https://libtmux.org/go/) |
| TypeScript | [libtmux/libtmux-ts](https://github.com/libtmux/libtmux-ts) | [npm](https://www.npmjs.com/package/libtmux) | Library, Workspace, MCP | [libtmux.org/ts/](https://libtmux.org/ts/) |
| C++ | [libtmux/libtmux-cxx](https://github.com/libtmux/libtmux-cxx) | Source | Library, Workspace, MCP | [libtmux.org/cxx/](https://libtmux.org/cxx/) |
| Swift | [libtmux/libtmux-swift](https://github.com/libtmux/libtmux-swift) | [Swift Package Index](https://swiftpackageindex.com/libtmux/libtmux-swift) | Library, Workspace, MCP | [libtmux.org/swift/](https://libtmux.org/swift/) |
| Java | [libtmux/libtmux-java](https://github.com/libtmux/libtmux-java) | [Maven Central](https://central.sonatype.com/artifact/io.github.libtmux/libtmux) | Library, Workspace, MCP | [libtmux.org/java/](https://libtmux.org/java/) |
| Kotlin | [libtmux/libtmux-java](https://github.com/libtmux/libtmux-java) | [Maven Central](https://central.sonatype.com/artifact/io.github.libtmux/libtmux-kotlin) | Library (JVM companion) | [libtmux.org/kotlin/](https://libtmux.org/kotlin/) |
| Scala | [libtmux/libtmux-java](https://github.com/libtmux/libtmux-java) | [Maven Central](https://central.sonatype.com/artifact/io.github.libtmux/libtmux-scala_3) | Library (JVM companion) | [libtmux.org/scala/](https://libtmux.org/scala/) |
| Clojure | [libtmux/libtmux-java](https://github.com/libtmux/libtmux-java) | Source | Library (JVM companion) | [libtmux.org/clojure/](https://libtmux.org/clojure/) |
| .NET / C# | [libtmux/libtmux-dotnet](https://github.com/libtmux/libtmux-dotnet) | [NuGet](https://www.nuget.org/packages/LibTmux) | Library, Workspace, MCP | [libtmux.org/csharp/](https://libtmux.org/csharp/) |
| F# | [libtmux/libtmux-dotnet](https://github.com/libtmux/libtmux-dotnet) | [NuGet](https://www.nuget.org/packages/LibTmux.FSharp) | Library (.NET companion) | [libtmux.org/fsharp/](https://libtmux.org/fsharp/) |
| Ruby | [libtmux/libtmux-ruby](https://github.com/libtmux/libtmux-ruby) | [RubyGems](https://rubygems.org/gems/libtmux) | Library, Workspace, MCP | [libtmux.org/ruby/](https://libtmux.org/ruby/) |
| Lua | [libtmux/libtmux-lua](https://github.com/libtmux/libtmux-lua) | [LuaRocks](https://luarocks.org/modules/tony/libtmux) | Library | [libtmux.org/lua/](https://libtmux.org/lua/) |
| PowerShell | [libtmux/libtmux-powershell](https://github.com/libtmux/libtmux-powershell) | [PowerShell Gallery](https://www.powershellgallery.com/packages/LibTmux) | Library, Workspace | [libtmux.org/powershell/](https://libtmux.org/powershell/) |
| Julia | [libtmux/libtmux-julia](https://github.com/libtmux/libtmux-julia) | Source | Library, Workspace, MCP | [libtmux.org/julia/](https://libtmux.org/julia/) |
| Elixir | [libtmux/libtmux-elixir](https://github.com/libtmux/libtmux-elixir) | [Hex](https://hex.pm/packages/libtmux) | Library | [libtmux.org/elixir/](https://libtmux.org/elixir/) |
| Erlang | [libtmux/libtmux-erlang](https://github.com/libtmux/libtmux-erlang) | [Hex](https://hex.pm/packages/libtmux_erlang) | Library | [libtmux.org/erlang/](https://libtmux.org/erlang/) |
| Haskell | [libtmux/libtmux-haskell](https://github.com/libtmux/libtmux-haskell) | Source | Library | [libtmux.org/haskell/](https://libtmux.org/haskell/) |
| OCaml | [libtmux/libtmux-ocaml](https://github.com/libtmux/libtmux-ocaml) | Source | Library, Workspace | [libtmux.org/ocaml/](https://libtmux.org/ocaml/) |
| Common Lisp | [libtmux/libtmux-lisp](https://github.com/libtmux/libtmux-lisp) | Source | Library, Workspace | [libtmux.org/lisp/](https://libtmux.org/lisp/) |
| Perl | [libtmux/libtmux-perl](https://github.com/libtmux/libtmux-perl) | [MetaCPAN](https://metacpan.org/dist/LibTmux) | Library, Workspace | [libtmux.org/perl/](https://libtmux.org/perl/) |
| Raku | [libtmux/libtmux-raku](https://github.com/libtmux/libtmux-raku) | [Raku Land](https://raku.land/zef:libtmux/LibTmux) | Library | [libtmux.org/raku/](https://libtmux.org/raku/) |

## Shared repositories

| Repository | Purpose |
| --- | --- |
| [libtmux/docs](https://github.com/libtmux/docs) | Source for [libtmux.org](https://libtmux.org/): guides, examples, prompts, `llms.txt`, and API references |
| [libtmux/.github](https://github.com/libtmux/.github) | Organization community defaults (`SECURITY.md`, `AI_POLICY.md`, `WRITING.md`) and shared GitHub Actions |
| [tmux-python](https://github.com/tmux-python) | Organization hosting the Python [libtmux](https://github.com/tmux-python/libtmux), [tmuxp](https://github.com/tmux-python/tmuxp), and [libtmux-mcp](https://github.com/tmux-python/libtmux-mcp) packages |

Packages in `libtmux` are experimental unless a repository's `README` states
otherwise; pin exact versions and review changes before upgrading. Open an issue
in the relevant repository before preparing a pull request, and read the
[AI policy](https://github.com/libtmux/.github/blob/main/AI_POLICY.md) and
[libtmux/.github](https://github.com/libtmux/.github) for organization defaults.
