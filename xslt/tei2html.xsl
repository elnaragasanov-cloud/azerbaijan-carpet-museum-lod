<?xml version="1.0" encoding="UTF-8"?>
<!--
  TEI -> HTML transformation for the Azerbaijan National Carpet Museum project.
  XSLT 1.0 (runs in any browser and in Python lxml).
  Produces: the annotated article, an index of all reconciled entities with links
  to authority files, the encoded relations and the bibliography.
-->
<xsl:stylesheet version="1.0"
  xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
  xmlns:tei="http://www.tei-c.org/ns/1.0"
  exclude-result-prefixes="tei">

  <xsl:output method="html" encoding="UTF-8" indent="yes"
    doctype-system="about:legacy-compat"/>

  <xsl:key name="id" match="*[@xml:id]" use="@xml:id"/>

  <!-- ================================================================ -->
  <!-- Helpers                                                          -->
  <!-- ================================================================ -->

  <!-- human readable label of any entity of the standOff -->
  <xsl:template name="label">
    <xsl:param name="e"/>
    <xsl:choose>
      <xsl:when test="$e/self::tei:person"><xsl:value-of select="$e/tei:persName[1]"/></xsl:when>
      <xsl:when test="$e/self::tei:org"><xsl:value-of select="$e/tei:orgName[1]"/></xsl:when>
      <xsl:when test="$e/self::tei:place"><xsl:value-of select="$e/tei:placeName[1]"/></xsl:when>
      <xsl:when test="$e/self::tei:object"><xsl:value-of select="$e/tei:objectIdentifier/tei:objectName"/></xsl:when>
      <xsl:when test="$e/self::tei:event"><xsl:value-of select="$e/tei:label"/></xsl:when>
      <xsl:when test="$e/self::tei:category"><xsl:value-of select="$e/tei:catDesc/tei:term"/></xsl:when>
      <xsl:when test="$e/self::tei:taxonomy"><xsl:value-of select="normalize-space($e/tei:bibl)"/></xsl:when>
      <xsl:when test="$e/self::tei:bibl"><xsl:value-of select="$e/tei:title"/></xsl:when>
      <xsl:when test="$e/self::tei:biblStruct"><xsl:value-of select="($e//tei:title[normalize-space()])[1]"/></xsl:when>
      <xsl:otherwise><xsl:value-of select="local-name($e)"/></xsl:otherwise>
    </xsl:choose>
  </xsl:template>

  <!-- css class of an entity, from the element that describes it -->
  <xsl:template name="kind">
    <xsl:param name="e"/>
    <xsl:choose>
      <xsl:when test="$e/self::tei:person">person</xsl:when>
      <xsl:when test="$e/self::tei:org">org</xsl:when>
      <xsl:when test="$e/self::tei:place">place</xsl:when>
      <xsl:when test="$e/self::tei:object">object</xsl:when>
      <xsl:when test="$e/self::tei:event">event</xsl:when>
      <xsl:when test="$e/self::tei:category or $e/self::tei:taxonomy">concept</xsl:when>
      <xsl:otherwise>work</xsl:otherwise>
    </xsl:choose>
  </xsl:template>

  <!-- link to an authority file from an <idno> -->
  <xsl:template match="tei:idno" mode="authority">
    <xsl:variable name="v" select="normalize-space(.)"/>
    <xsl:variable name="href">
      <xsl:choose>
        <xsl:when test="@type='Wikidata'">https://www.wikidata.org/wiki/<xsl:value-of select="$v"/></xsl:when>
        <xsl:when test="@type='VIAF'">https://viaf.org/viaf/<xsl:value-of select="$v"/></xsl:when>
        <xsl:when test="@type='LCNAF'">https://id.loc.gov/authorities/names/<xsl:value-of select="$v"/></xsl:when>
        <xsl:when test="@type='LCSH'">https://id.loc.gov/authorities/subjects/<xsl:value-of select="$v"/></xsl:when>
        <xsl:when test="@type='GND'">https://d-nb.info/gnd/<xsl:value-of select="$v"/></xsl:when>
        <xsl:when test="@type='GeoNames'">https://www.geonames.org/<xsl:value-of select="$v"/></xsl:when>
        <xsl:when test="@type='AAT'">http://vocab.getty.edu/page/aat/<xsl:value-of select="$v"/></xsl:when>
        <xsl:when test="@type='ULAN'">http://vocab.getty.edu/page/ulan/<xsl:value-of select="$v"/></xsl:when>
        <xsl:when test="@type='DOI'">https://doi.org/<xsl:value-of select="$v"/></xsl:when>
        <xsl:when test="@type='ISBN'">https://search.worldcat.org/search?q=bn:<xsl:value-of select="translate($v, '-', '')"/></xsl:when>
        <xsl:otherwise><xsl:value-of select="$v"/></xsl:otherwise>
      </xsl:choose>
    </xsl:variable>
    <a class="auth auth-{translate(@type, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')}" href="{$href}" target="_blank" rel="noopener">
      <xsl:choose>
        <xsl:when test="@type='URI'">web</xsl:when>
        <xsl:otherwise><xsl:value-of select="@type"/></xsl:otherwise>
      </xsl:choose>
      <xsl:if test="@type!='URI'">
        <xsl:text> </xsl:text><span class="auth-id"><xsl:value-of select="$v"/></span>
      </xsl:if>
    </a>
    <xsl:text> </xsl:text>
  </xsl:template>

  <!-- ================================================================ -->
  <!-- Page                                                             -->
  <!-- ================================================================ -->
  <xsl:template match="/">
    <html lang="en">
      <head>
        <meta charset="UTF-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1"/>
        <title><xsl:value-of select="//tei:titleStmt/tei:title"/></title>
        <link rel="stylesheet" href="../css/style.css"/>
      </head>
      <body class="tei-view">
        <header class="site-header">
          <a class="brand" href="../index.html">Azerbaijan National Carpet Museum <span>· LOD project</span></a>
          <nav aria-label="Main">
            <a href="../index.html">Home</a>
            <a href="../knowledge-organization.html">Knowledge Organization</a>
            <a href="../knowledge-representation.html" aria-current="page">Knowledge Representation</a>
            <a href="../contacts.html">Contacts</a>
          </nav>
        </header>

        <main class="wrap">
          <section class="hero small">
            <p class="kicker">XML/TEI → HTML (XSLT 1.0)</p>
            <h1><xsl:value-of select="//tei:titleStmt/tei:title"/></h1>
            <p class="meta">
              Source: <a href="{//tei:sourceDesc//tei:idno[@type='URI']}"><xsl:value-of select="//tei:sourceDesc//tei:idno[@type='URI']"/></a>,
              revision <xsl:value-of select="//tei:sourceDesc//tei:idno[@type='revision']"/>
              (<xsl:value-of select="//tei:sourceDesc//tei:date"/>).
              Licence: <a href="{//tei:licence/@target}">CC BY-SA 4.0</a>.
            </p>
            <p class="actions">
              <a class="btn ghost" href="#article">Article</a>
              <a class="btn ghost" href="#entities">Entities</a>
              <a class="btn ghost" href="#relations">Relations</a>
              <a class="btn ghost" href="#references">References</a>
              <a class="btn ghost" href="../knowledge-representation.html#tei">← Back to the TEI encoding</a>
            </p>
          </section>

          <!-- legend / filters -->
          <div class="legend" id="legend">
            <span class="legend-title">Show annotations:</span>
            <label><input type="checkbox" data-kind="person" checked="checked"/><span class="ent person">people</span></label>
            <label><input type="checkbox" data-kind="org" checked="checked"/><span class="ent org">organisations</span></label>
            <label><input type="checkbox" data-kind="place" checked="checked"/><span class="ent place">places</span></label>
            <label><input type="checkbox" data-kind="object" checked="checked"/><span class="ent object">objects</span></label>
            <label><input type="checkbox" data-kind="event" checked="checked"/><span class="ent event">events</span></label>
            <label><input type="checkbox" data-kind="concept" checked="checked"/><span class="ent concept">concepts</span></label>
            <label><input type="checkbox" data-kind="date" checked="checked"/><span class="ent date">dates</span></label>
            <label><input type="checkbox" data-kind="quote" checked="checked"/><span class="ent quote">quotations</span></label>
          </div>

          <article id="article" class="tei-article">
            <xsl:apply-templates select="//tei:body"/>
          </article>

          <section id="entities" class="entity-index">
            <h2>Entities and authority files</h2>
            <p class="note">Every entity mentioned in the article is described once in the TEI <code>&lt;standOff&gt;</code> and reconciled with external authority files.</p>
            <xsl:call-template name="entity-group">
              <xsl:with-param name="title">People</xsl:with-param>
              <xsl:with-param name="items" select="//tei:listPerson/tei:person"/>
            </xsl:call-template>
            <xsl:call-template name="entity-group">
              <xsl:with-param name="title">Organisations</xsl:with-param>
              <xsl:with-param name="items" select="//tei:listOrg/tei:org"/>
            </xsl:call-template>
            <xsl:call-template name="entity-group">
              <xsl:with-param name="title">Places</xsl:with-param>
              <xsl:with-param name="items" select="//tei:listPlace/tei:place"/>
            </xsl:call-template>
            <xsl:call-template name="entity-group">
              <xsl:with-param name="title">Cultural objects</xsl:with-param>
              <xsl:with-param name="items" select="//tei:listObject/tei:object"/>
            </xsl:call-template>
            <xsl:call-template name="entity-group">
              <xsl:with-param name="title">Events</xsl:with-param>
              <xsl:with-param name="items" select="//tei:listEvent/tei:event"/>
            </xsl:call-template>
            <xsl:call-template name="entity-group">
              <xsl:with-param name="title">Concepts (SKOS)</xsl:with-param>
              <xsl:with-param name="items" select="//tei:taxonomy | //tei:category"/>
            </xsl:call-template>
            <xsl:call-template name="entity-group">
              <xsl:with-param name="title">Mentioned works</xsl:with-param>
              <xsl:with-param name="items" select="//tei:listBibl[@type='mentioned-works']/tei:bibl"/>
            </xsl:call-template>
          </section>

          <section id="relations">
            <h2>Encoded relations (<xsl:value-of select="count(//tei:relation)"/>)</h2>
            <p class="note">The TEI <code>&lt;listRelation&gt;</code> encodes the ontology: each relation uses a property of an existing vocabulary (prefixes declared in <code>&lt;listPrefixDef&gt;</code>) and becomes one or more RDF triples.</p>
            <div class="table-wrap">
              <table class="relations">
                <thead><tr><th>Subject</th><th>Property</th><th>Object</th></tr></thead>
                <tbody>
                  <xsl:apply-templates select="//tei:relation"/>
                </tbody>
              </table>
            </div>
          </section>

          <section id="references">
            <h2>References (<xsl:value-of select="count(//tei:listBibl[@type='references']/tei:biblStruct)"/>)</h2>
            <ol class="references">
              <xsl:apply-templates select="//tei:listBibl[@type='references']/tei:biblStruct"/>
            </ol>
          </section>
        </main>

        <footer class="site-footer">
          <p>Generated from <a href="../tei/carpet-museum.xml">tei/carpet-museum.xml</a> with <a href="../xslt/tei2html.xsl">xslt/tei2html.xsl</a>.</p>
        </footer>

        <script>
          document.querySelectorAll('#legend input').forEach(function (cb) {
            cb.addEventListener('change', function () {
              document.body.classList.toggle('hide-' + cb.dataset.kind, !cb.checked);
            });
          });
        </script>
      </body>
    </html>
  </xsl:template>

  <!-- ================================================================ -->
  <!-- Text                                                             -->
  <!-- ================================================================ -->
  <xsl:template match="tei:body">
    <xsl:apply-templates/>
  </xsl:template>

  <xsl:template match="tei:div[@type='infobox']">
    <aside class="infobox">
      <h3><xsl:value-of select="tei:head"/></h3>
      <dl>
        <xsl:for-each select="tei:list/tei:label">
          <dt><xsl:value-of select="."/></dt>
          <dd><xsl:apply-templates select="following-sibling::tei:item[1]/node()"/></dd>
        </xsl:for-each>
      </dl>
    </aside>
  </xsl:template>

  <xsl:template match="tei:div">
    <section class="{@type}">
      <xsl:if test="@xml:id"><xsl:attribute name="id"><xsl:value-of select="@xml:id"/></xsl:attribute></xsl:if>
      <xsl:apply-templates/>
    </section>
  </xsl:template>

  <xsl:template match="tei:div/tei:head">
    <xsl:choose>
      <xsl:when test="count(ancestor::tei:div) = 1"><h2><xsl:apply-templates/></h2></xsl:when>
      <xsl:otherwise><h3><xsl:apply-templates/></h3></xsl:otherwise>
    </xsl:choose>
  </xsl:template>

  <xsl:template match="tei:p"><p><xsl:apply-templates/></p></xsl:template>

  <xsl:template match="tei:list[not(@type)]">
    <ul><xsl:for-each select="tei:item"><li><xsl:apply-templates/></li></xsl:for-each></ul>
  </xsl:template>

  <xsl:template match="tei:ref[@target]">
    <a href="{@target}"><xsl:apply-templates/></a>
  </xsl:template>

  <xsl:template match="tei:foreign">
    <i lang="{@xml:lang}"><xsl:apply-templates/></i>
  </xsl:template>

  <xsl:template match="tei:mentioned"><em class="mentioned"><xsl:apply-templates/></em></xsl:template>

  <xsl:template match="tei:num"><data class="num" value="{@value}"><xsl:apply-templates/></data></xsl:template>

  <xsl:template match="tei:geo">
    <xsl:value-of select="translate(normalize-space(.), ' ', ', ')"/>
  </xsl:template>

  <!-- named entities pointing to the standOff -->
  <xsl:template match="tei:persName[@ref] | tei:orgName[@ref] | tei:placeName[@ref] | tei:objectName[@ref]
                       | tei:term[@ref] | tei:rs[@ref] | tei:title[@ref]">
    <xsl:variable name="target" select="key('id', substring-after(@ref, '#'))"/>
    <xsl:variable name="kind"><xsl:call-template name="kind"><xsl:with-param name="e" select="$target"/></xsl:call-template></xsl:variable>
    <xsl:variable name="label"><xsl:call-template name="label"><xsl:with-param name="e" select="$target"/></xsl:call-template></xsl:variable>
    <!-- HTML links cannot be nested: an entity that contains other entities becomes a span -->
    <xsl:variable name="tag"><xsl:choose><xsl:when test="descendant::*[@ref or @target]">span</xsl:when><xsl:otherwise>a</xsl:otherwise></xsl:choose></xsl:variable>
    <xsl:element name="{$tag}">
      <xsl:attribute name="class">ent <xsl:value-of select="$kind"/><xsl:if test="self::tei:title"> ent-title</xsl:if></xsl:attribute>
      <xsl:if test="$tag = 'a'"><xsl:attribute name="href">#ent-<xsl:value-of select="substring-after(@ref, '#')"/></xsl:attribute></xsl:if>
      <xsl:attribute name="title">
        <xsl:value-of select="$label"/>
        <xsl:for-each select="$target//tei:idno[@type='Wikidata'][1]"> · Wikidata <xsl:value-of select="."/></xsl:for-each>
      </xsl:attribute>
      <xsl:apply-templates/>
    </xsl:element>
  </xsl:template>

  <xsl:template match="tei:title[not(@ref)]"><cite><xsl:apply-templates/></cite></xsl:template>
  <xsl:template match="tei:placeName[not(@ref)] | tei:term[not(@ref)]"><xsl:apply-templates/></xsl:template>

  <xsl:template match="tei:date">
    <time class="ent date">
      <xsl:attribute name="datetime"><xsl:value-of select="@when | @from | @notBefore"/></xsl:attribute>
      <xsl:attribute name="title">
        <xsl:choose>
          <xsl:when test="@when">when = <xsl:value-of select="@when"/></xsl:when>
          <xsl:when test="@from">from <xsl:value-of select="@from"/> to <xsl:value-of select="@to"/></xsl:when>
          <xsl:otherwise>between <xsl:value-of select="@notBefore"/> and <xsl:value-of select="@notAfter"/></xsl:otherwise>
        </xsl:choose>
      </xsl:attribute>
      <xsl:apply-templates/>
    </time>
  </xsl:template>

  <!-- citations -->
  <xsl:template match="tei:ptr[@type='citation']">
    <xsl:variable name="b" select="key('id', substring-after(@target, '#'))"/>
    <sup class="cite">
      <a href="#ref-{substring-after(@target, '#')}">
        <xsl:attribute name="title"><xsl:call-template name="label"><xsl:with-param name="e" select="$b"/></xsl:call-template></xsl:attribute>
        <xsl:text>[</xsl:text><xsl:value-of select="number(substring-after(@target, '#b'))"/><xsl:text>]</xsl:text>
      </a>
    </sup>
  </xsl:template>

  <!-- quotations -->
  <xsl:template match="tei:quote">
    <q class="ent quote"><xsl:apply-templates/></q>
  </xsl:template>

  <xsl:template match="tei:cit[@type='blockquote']">
    <blockquote class="ent quote">
      <xsl:apply-templates select="tei:quote/node()"/>
      <footer>
        — Mozaffari &amp; Barry, <cite>International Journal of Heritage Studies</cite>
        <xsl:if test="tei:bibl/tei:biblScope">, p. <xsl:value-of select="tei:bibl/tei:biblScope"/></xsl:if>
        <xsl:apply-templates select="tei:bibl/tei:ptr"/>
      </footer>
    </blockquote>
  </xsl:template>

  <!-- ================================================================ -->
  <!-- Entity index                                                     -->
  <!-- ================================================================ -->
  <xsl:template name="entity-group">
    <xsl:param name="title"/>
    <xsl:param name="items"/>
    <h3><xsl:value-of select="$title"/> <span class="count"><xsl:value-of select="count($items)"/></span></h3>
    <div class="cards">
      <xsl:for-each select="$items">
        <xsl:variable name="kind"><xsl:call-template name="kind"><xsl:with-param name="e" select="."/></xsl:call-template></xsl:variable>
        <div class="card {$kind}" id="ent-{@xml:id}">
          <h4><xsl:call-template name="label"><xsl:with-param name="e" select="."/></xsl:call-template></h4>
          <p class="card-meta">
            <code>#<xsl:value-of select="@xml:id"/></code>
            <xsl:if test="@type"> · <xsl:value-of select="@type"/></xsl:if>
            <xsl:if test="@when"> · <xsl:value-of select="@when"/></xsl:if>
            <xsl:if test="@from"> · <xsl:value-of select="@from"/>–<xsl:value-of select="@to"/></xsl:if>
          </p>
          <xsl:if test="tei:occupation"><p><xsl:value-of select="tei:occupation"/>
            <xsl:if test="tei:birth"> (b. <xsl:value-of select="substring(tei:birth/@when, 1, 4)"/>, <xsl:value-of select="tei:birth/tei:placeName"/>
              <xsl:if test="tei:death"> – d. <xsl:value-of select="tei:death/@when"/>, <xsl:value-of select="tei:death/tei:placeName"/></xsl:if>)</xsl:if>
          </p></xsl:if>
          <xsl:if test="tei:desc"><p><xsl:value-of select="tei:desc"/></p></xsl:if>
          <xsl:if test="tei:history">
            <p>
              <xsl:if test="tei:history/tei:origin"><xsl:value-of select="normalize-space(tei:history/tei:origin)"/>. </xsl:if>
              <xsl:value-of select="normalize-space(tei:history/tei:acquisition)"/>
            </p>
          </xsl:if>
          <xsl:if test="self::tei:object/tei:note"><p><xsl:value-of select="normalize-space(tei:note)"/></p></xsl:if>
          <xsl:if test="self::tei:category[parent::tei:category]">
            <p>broader: <xsl:value-of select="../tei:catDesc/tei:term"/></p>
          </xsl:if>
          <p class="auths">
            <xsl:apply-templates select="tei:idno | tei:catDesc/tei:idno | tei:objectIdentifier/tei:idno" mode="authority"/>
            <xsl:if test="not(tei:idno | tei:catDesc/tei:idno | tei:objectIdentifier/tei:idno)"><span class="no-auth">local entity (no authority record)</span></xsl:if>
          </p>
        </div>
      </xsl:for-each>
    </div>
  </xsl:template>

  <!-- relations table -->
  <xsl:template match="tei:relation">
    <xsl:variable name="rel" select="."/>
    <tr>
      <td>
        <xsl:call-template name="ptr-list"><xsl:with-param name="list" select="normalize-space(concat(@active, ' ', @mutual))"/></xsl:call-template>
      </td>
      <td><code><xsl:value-of select="@ref"/></code><br/><small><xsl:value-of select="@name"/></small></td>
      <td>
        <xsl:choose>
          <xsl:when test="@passive"><xsl:call-template name="ptr-list"><xsl:with-param name="list" select="normalize-space(@passive)"/></xsl:call-template></xsl:when>
          <xsl:otherwise><small>(mutual)</small></xsl:otherwise>
        </xsl:choose>
      </td>
    </tr>
  </xsl:template>

  <!-- recursive: a whitespace-separated list of #pointers -> links -->
  <xsl:template name="ptr-list">
    <xsl:param name="list"/>
    <xsl:variable name="head">
      <xsl:choose>
        <xsl:when test="contains($list, ' ')"><xsl:value-of select="substring-before($list, ' ')"/></xsl:when>
        <xsl:otherwise><xsl:value-of select="$list"/></xsl:otherwise>
      </xsl:choose>
    </xsl:variable>
    <xsl:if test="$head != ''">
      <xsl:variable name="id" select="substring-after($head, '#')"/>
      <xsl:variable name="e" select="key('id', $id)"/>
      <xsl:variable name="kind"><xsl:call-template name="kind"><xsl:with-param name="e" select="$e"/></xsl:call-template></xsl:variable>
      <xsl:choose>
      <xsl:when test="starts-with($head, 'http')">
        <a href="{$head}"><xsl:value-of select="(//tei:relation/tei:desc/tei:name[@ref = $head])[1]"/></a>
      </xsl:when>
      <xsl:otherwise>
      <a class="ent {$kind}">
        <xsl:attribute name="href">
          <xsl:choose>
            <xsl:when test="$e/self::tei:biblStruct">#ref-<xsl:value-of select="$id"/></xsl:when>
            <xsl:otherwise>#ent-<xsl:value-of select="$id"/></xsl:otherwise>
          </xsl:choose>
        </xsl:attribute>
        <xsl:call-template name="label"><xsl:with-param name="e" select="$e"/></xsl:call-template>
      </a>
      </xsl:otherwise>
      </xsl:choose>
      <xsl:if test="contains($list, ' ')">
        <xsl:text>, </xsl:text>
        <xsl:call-template name="ptr-list"><xsl:with-param name="list" select="substring-after($list, ' ')"/></xsl:call-template>
      </xsl:if>
    </xsl:if>
  </xsl:template>

  <!-- ================================================================ -->
  <!-- References                                                       -->
  <!-- ================================================================ -->
  <xsl:template match="tei:biblStruct">
    <li id="ref-{@xml:id}" value="{number(substring-after(@xml:id, 'b'))}">
      <xsl:for-each select=".//tei:author">
        <xsl:value-of select="tei:persName/tei:surname"/>, <xsl:value-of select="tei:persName/tei:forename"/>
        <xsl:choose><xsl:when test="position() != last()"> &amp; </xsl:when><xsl:otherwise>. </xsl:otherwise></xsl:choose>
      </xsl:for-each>
      <xsl:choose>
        <xsl:when test="tei:analytic">
          <xsl:variable name="url" select="tei:analytic/tei:idno[@type='URI']"/>
          <xsl:text>“</xsl:text>
          <xsl:choose>
            <xsl:when test="$url"><a href="{$url}" target="_blank" rel="noopener"><xsl:value-of select="tei:analytic/tei:title"/></a></xsl:when>
            <xsl:otherwise><xsl:value-of select="tei:analytic/tei:title"/></xsl:otherwise>
          </xsl:choose>
          <xsl:text>”. </xsl:text>
          <xsl:if test="normalize-space(tei:monogr/tei:title)"><i><xsl:value-of select="tei:monogr/tei:title"/></i><xsl:text> </xsl:text></xsl:if>
          <xsl:for-each select="tei:monogr/tei:imprint/tei:biblScope[@unit='volume']"><xsl:value-of select="."/></xsl:for-each>
          <xsl:for-each select="tei:monogr/tei:imprint/tei:biblScope[@unit='issue']">(<xsl:value-of select="."/>)</xsl:for-each>
        </xsl:when>
        <xsl:otherwise>
          <i><xsl:value-of select="tei:monogr/tei:title"/></i>. <xsl:value-of select="tei:monogr/tei:imprint/tei:pubPlace"/>: <xsl:value-of select="tei:monogr/tei:imprint/tei:publisher"/>
        </xsl:otherwise>
      </xsl:choose>
      <xsl:if test="normalize-space(tei:monogr/tei:imprint/tei:date)"> (<xsl:value-of select="tei:monogr/tei:imprint/tei:date"/>)</xsl:if>
      <xsl:text>. </xsl:text>
      <xsl:apply-templates select=".//tei:idno[@type='DOI' or @type='ISBN']" mode="authority"/>
    </li>
  </xsl:template>

  <!-- the standOff is not printed as running text -->
  <xsl:template match="tei:teiHeader | tei:standOff"/>

</xsl:stylesheet>
