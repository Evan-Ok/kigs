<?xml version='1.0' encoding='utf-8'?>
<qgis labelsEnabled="0" symbologyReferenceScale="-1" maxScale="0" hasScaleBasedVisibilityFlag="1" simplifyDrawingHints="1" simplifyLocal="1" version="3.44.11-Solothurn" minScale="145000" autoRefreshTime="0" styleCategories="Symbology|Rendering|Labeling" simplifyDrawingTol="1" autoRefreshMode="Disabled" simplifyMaxScale="1" readOnly="0" simplifyAlgorithm="0"><renderer-v2 symbollevels="0" forceraster="0" type="RuleRenderer" referencescale="-1" enableorderby="0">
    <rules key="{d77b748a-c37e-46d3-88d2-48d7ab4f49b6}">
      <rule filter=" NOT &quot;BUILDING&quot; in (  'hospital',  'clinic' ,  'doctors' ,  'policlinic' ,  'polyclinic',  'school' , 'university' , 'university;yes',  'kindergarten' ,  'kindergarten;yes' ,  'garage' ,  'garages'  )" label="Здания" symbol="0" key="{e41ef583-9686-4bd7-a407-38122f3ff02a}" />
      <rule filter=" &quot;BUILDING&quot; in ( 'hospital',  'clinic' ,  'doctors' ,  'policlinic' ,  'polyclinic' )" label="Больница" symbol="1" key="{43b89a41-f467-40f2-b54b-1e5677612d4f}" />
      <rule filter=" &quot;BUILDING&quot; in ( 'school' , 'university' , 'university;yes',  'kindergarten' ,  'kindergarten;yes'  )" label="Образование" symbol="2" key="{7e35315e-68a4-4eaf-bbbe-d40862dbda24}" />
      <rule filter="&quot;BUILDING&quot; in ( 'garage' ,  'garages'  )" label="Гаражи" symbol="3" key="{58cb5d3b-f17d-4d64-aaa9-197c36b3380e}" />
    </rules>
    <symbols>
      <symbol is_animated="0" frame_rate="10" alpha="1" force_rhr="0" name="0" type="fill" clip_to_extent="1">
        <data_defined_properties>
          <Option type="Map">
            <Option value="" name="name" type="QString" />
            <Option name="properties" />
            <Option value="collection" name="type" type="QString" />
          </Option>
        </data_defined_properties>
        <layer id="{35844a3b-8e45-4feb-906e-01c569ab485f}" enabled="1" pass="0" locked="0" class="SimpleFill">
          <Option type="Map">
            <Option value="3x:0,0,0,0,0,0" name="border_width_map_unit_scale" type="QString" />
            <Option value="239,230,214,255,rgb:0.9372549,0.9019608,0.8392157,1" name="color" type="QString" />
            <Option value="bevel" name="joinstyle" type="QString" />
            <Option value="0,0" name="offset" type="QString" />
            <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="219,205,182,255,rgb:0.8588235,0.8039216,0.7137255,1" name="outline_color" type="QString" />
            <Option value="solid" name="outline_style" type="QString" />
            <Option value="0.15" name="outline_width" type="QString" />
            <Option value="MM" name="outline_width_unit" type="QString" />
            <Option value="solid" name="style" type="QString" />
          </Option>
          <effect enabled="1" type="effectStack">
            <effect type="dropShadow">
              <Option type="Map">
                <Option value="13" name="blend_mode" type="QString" />
                <Option value="1.6" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="192,170,148,255,rgb:0.7529412,0.6666667,0.5803922,1" name="color" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="1" name="enabled" type="QString" />
                <Option value="120" name="offset_angle" type="QString" />
                <Option value="1" name="offset_distance" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="offset_unit_scale" type="QString" />
                <Option value="0.8" name="opacity" type="QString" />
              </Option>
            </effect>
            <effect type="outerGlow">
              <Option type="Map">
                <Option value="0" name="blend_mode" type="QString" />
                <Option value="2.645" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="69,116,40,255,rgb:0.2705882,0.454902,0.1568627,1" name="color1" type="QString" />
                <Option value="188,220,60,255,rgb:0.7372549,0.8627451,0.2352941,1" name="color2" type="QString" />
                <Option value="0" name="color_type" type="QString" />
                <Option value="ccw" name="direction" type="QString" />
                <Option value="0" name="discrete" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="0" name="enabled" type="QString" />
                <Option value="0.5" name="opacity" type="QString" />
                <Option value="gradient" name="rampType" type="QString" />
                <Option value="255,255,255,255,rgb:1,1,1,1" name="single_color" type="QString" />
                <Option value="rgb" name="spec" type="QString" />
                <Option value="2" name="spread" type="QString" />
                <Option value="MM" name="spread_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="spread_unit_scale" type="QString" />
              </Option>
            </effect>
            <effect type="drawSource">
              <Option type="Map">
                <Option value="0" name="blend_mode" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="1" name="enabled" type="QString" />
                <Option value="1" name="opacity" type="QString" />
              </Option>
            </effect>
            <effect type="innerShadow">
              <Option type="Map">
                <Option value="13" name="blend_mode" type="QString" />
                <Option value="2.645" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="0,0,0,255,rgb:0,0,0,1" name="color" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="0" name="enabled" type="QString" />
                <Option value="135" name="offset_angle" type="QString" />
                <Option value="2" name="offset_distance" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="offset_unit_scale" type="QString" />
                <Option value="1" name="opacity" type="QString" />
              </Option>
            </effect>
            <effect type="innerGlow">
              <Option type="Map">
                <Option value="0" name="blend_mode" type="QString" />
                <Option value="2.645" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="69,116,40,255,rgb:0.2705882,0.454902,0.1568627,1" name="color1" type="QString" />
                <Option value="188,220,60,255,rgb:0.7372549,0.8627451,0.2352941,1" name="color2" type="QString" />
                <Option value="0" name="color_type" type="QString" />
                <Option value="ccw" name="direction" type="QString" />
                <Option value="0" name="discrete" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="0" name="enabled" type="QString" />
                <Option value="0.5" name="opacity" type="QString" />
                <Option value="gradient" name="rampType" type="QString" />
                <Option value="255,255,255,255,rgb:1,1,1,1" name="single_color" type="QString" />
                <Option value="rgb" name="spec" type="QString" />
                <Option value="2" name="spread" type="QString" />
                <Option value="MM" name="spread_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="spread_unit_scale" type="QString" />
              </Option>
            </effect>
          </effect>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &lt;= 2250" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
        </layer>
        <layer id="{7d7270ad-b05d-428f-867c-5b46ac36a516}" enabled="1" pass="0" locked="0" class="SimpleFill">
          <Option type="Map">
            <Option value="3x:0,0,0,0,0,0" name="border_width_map_unit_scale" type="QString" />
            <Option value="114,155,111,255,rgb:0.4470588,0.6078431,0.4352941,1" name="color" type="QString" />
            <Option value="bevel" name="joinstyle" type="QString" />
            <Option value="0,0" name="offset" type="QString" />
            <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="219,205,182,255,rgb:0.8588235,0.8039216,0.7137255,1" name="outline_color" type="QString" />
            <Option value="solid" name="outline_style" type="QString" />
            <Option value="0.15" name="outline_width" type="QString" />
            <Option value="MM" name="outline_width_unit" type="QString" />
            <Option value="solid" name="style" type="QString" />
          </Option>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &gt;= 2250 AND @map_scale &lt;= 145000" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
                <Option name="fillColor" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="CASE&#13;&#10;  WHEN @map_scale &gt; 9000 THEN '#EFECE6'&#13;&#10;  WHEN @map_scale &gt; 4500 THEN '#EDE9E3'&#13;&#10;  ELSE '#F2E9D9'&#13;&#10;END" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
                <Option name="outlineStyle" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="CASE&#13;&#10;  WHEN @map_scale &gt; 4500 THEN 'no'&#13;&#10;  ELSE 'solid'&#13;&#10;END" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
        </layer>
      </symbol>
      <symbol is_animated="0" frame_rate="10" alpha="1" force_rhr="0" name="1" type="fill" clip_to_extent="1">
        <data_defined_properties>
          <Option type="Map">
            <Option value="" name="name" type="QString" />
            <Option name="properties" />
            <Option value="collection" name="type" type="QString" />
          </Option>
        </data_defined_properties>
        <layer id="{ce099cb5-f292-47c9-8cb2-db727fba7158}" enabled="1" pass="0" locked="0" class="SimpleFill">
          <Option type="Map">
            <Option value="3x:0,0,0,0,0,0" name="border_width_map_unit_scale" type="QString" />
            <Option value="242,217,218,255,rgb:0.9490196,0.8509804,0.854902,1" name="color" type="QString" />
            <Option value="bevel" name="joinstyle" type="QString" />
            <Option value="0,0" name="offset" type="QString" />
            <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="231,182,185,255,rgb:0.9058824,0.7137255,0.7254902,1" name="outline_color" type="QString" />
            <Option value="solid" name="outline_style" type="QString" />
            <Option value="0.15" name="outline_width" type="QString" />
            <Option value="MM" name="outline_width_unit" type="QString" />
            <Option value="solid" name="style" type="QString" />
          </Option>
          <effect enabled="1" type="effectStack">
            <effect type="dropShadow">
              <Option type="Map">
                <Option value="13" name="blend_mode" type="QString" />
                <Option value="1.6" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="192,170,148,255,rgb:0.7529412,0.6666667,0.5803922,1" name="color" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="1" name="enabled" type="QString" />
                <Option value="120" name="offset_angle" type="QString" />
                <Option value="1" name="offset_distance" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="offset_unit_scale" type="QString" />
                <Option value="1" name="opacity" type="QString" />
              </Option>
            </effect>
            <effect type="outerGlow">
              <Option type="Map">
                <Option value="0" name="blend_mode" type="QString" />
                <Option value="2.645" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="69,116,40,255,rgb:0.2705882,0.454902,0.1568627,1" name="color1" type="QString" />
                <Option value="188,220,60,255,rgb:0.7372549,0.8627451,0.2352941,1" name="color2" type="QString" />
                <Option value="0" name="color_type" type="QString" />
                <Option value="ccw" name="direction" type="QString" />
                <Option value="0" name="discrete" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="0" name="enabled" type="QString" />
                <Option value="0.5" name="opacity" type="QString" />
                <Option value="gradient" name="rampType" type="QString" />
                <Option value="255,255,255,255,rgb:1,1,1,1" name="single_color" type="QString" />
                <Option value="rgb" name="spec" type="QString" />
                <Option value="2" name="spread" type="QString" />
                <Option value="MM" name="spread_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="spread_unit_scale" type="QString" />
              </Option>
            </effect>
            <effect type="drawSource">
              <Option type="Map">
                <Option value="0" name="blend_mode" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="1" name="enabled" type="QString" />
                <Option value="1" name="opacity" type="QString" />
              </Option>
            </effect>
            <effect type="innerShadow">
              <Option type="Map">
                <Option value="13" name="blend_mode" type="QString" />
                <Option value="2.645" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="0,0,0,255,rgb:0,0,0,1" name="color" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="0" name="enabled" type="QString" />
                <Option value="135" name="offset_angle" type="QString" />
                <Option value="2" name="offset_distance" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="offset_unit_scale" type="QString" />
                <Option value="1" name="opacity" type="QString" />
              </Option>
            </effect>
            <effect type="innerGlow">
              <Option type="Map">
                <Option value="0" name="blend_mode" type="QString" />
                <Option value="2.645" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="69,116,40,255,rgb:0.2705882,0.454902,0.1568627,1" name="color1" type="QString" />
                <Option value="188,220,60,255,rgb:0.7372549,0.8627451,0.2352941,1" name="color2" type="QString" />
                <Option value="0" name="color_type" type="QString" />
                <Option value="ccw" name="direction" type="QString" />
                <Option value="0" name="discrete" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="0" name="enabled" type="QString" />
                <Option value="0.5" name="opacity" type="QString" />
                <Option value="gradient" name="rampType" type="QString" />
                <Option value="255,255,255,255,rgb:1,1,1,1" name="single_color" type="QString" />
                <Option value="rgb" name="spec" type="QString" />
                <Option value="2" name="spread" type="QString" />
                <Option value="MM" name="spread_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="spread_unit_scale" type="QString" />
              </Option>
            </effect>
          </effect>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &lt;= 2250" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
        </layer>
        <layer id="{7d7270ad-b05d-428f-867c-5b46ac36a516}" enabled="1" pass="0" locked="0" class="SimpleFill">
          <Option type="Map">
            <Option value="3x:0,0,0,0,0,0" name="border_width_map_unit_scale" type="QString" />
            <Option value="114,155,111,255,rgb:0.4470588,0.6078431,0.4352941,1" name="color" type="QString" />
            <Option value="bevel" name="joinstyle" type="QString" />
            <Option value="0,0" name="offset" type="QString" />
            <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="231,182,185,255,rgb:0.9058824,0.7137255,0.7254902,1" name="outline_color" type="QString" />
            <Option value="solid" name="outline_style" type="QString" />
            <Option value="0.15" name="outline_width" type="QString" />
            <Option value="MM" name="outline_width_unit" type="QString" />
            <Option value="solid" name="style" type="QString" />
          </Option>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &gt;= 2250 AND @map_scale &lt;= 145000" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
                <Option name="fillColor" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="CASE&#13;&#10;  WHEN @map_scale &gt; 9000 THEN '#F7E4E5'&#13;&#10;  WHEN @map_scale &gt; 4500 THEN '#F7E4E5'&#13;&#10;  ELSE '#F2D9DA'&#13;&#10;END" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
                <Option name="outlineStyle" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="CASE&#13;&#10;  WHEN @map_scale &gt; 4500 THEN 'no'&#13;&#10;  ELSE 'solid'&#13;&#10;END" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
        </layer>
      </symbol>
      <symbol is_animated="0" frame_rate="10" alpha="1" force_rhr="0" name="2" type="fill" clip_to_extent="1">
        <data_defined_properties>
          <Option type="Map">
            <Option value="" name="name" type="QString" />
            <Option name="properties" />
            <Option value="collection" name="type" type="QString" />
          </Option>
        </data_defined_properties>
        <layer id="{886a22f2-a872-4c00-82b8-f70bde36b402}" enabled="1" pass="0" locked="0" class="SimpleFill">
          <Option type="Map">
            <Option value="3x:0,0,0,0,0,0" name="border_width_map_unit_scale" type="QString" />
            <Option value="229,227,232,255,rgb:0.8980392,0.8901961,0.9098039,1" name="color" type="QString" />
            <Option value="bevel" name="joinstyle" type="QString" />
            <Option value="0,0" name="offset" type="QString" />
            <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="232,228,237,255,rgb:0.9098039,0.8941176,0.9294118,1" name="outline_color" type="QString" />
            <Option value="solid" name="outline_style" type="QString" />
            <Option value="0.26" name="outline_width" type="QString" />
            <Option value="MM" name="outline_width_unit" type="QString" />
            <Option value="solid" name="style" type="QString" />
          </Option>
          <effect enabled="1" type="effectStack">
            <effect type="dropShadow">
              <Option type="Map">
                <Option value="13" name="blend_mode" type="QString" />
                <Option value="1.6" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="192,176,167,255,rgb:0.7529412,0.6901961,0.654902,1" name="color" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="1" name="enabled" type="QString" />
                <Option value="120" name="offset_angle" type="QString" />
                <Option value="1" name="offset_distance" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="offset_unit_scale" type="QString" />
                <Option value="1" name="opacity" type="QString" />
              </Option>
            </effect>
            <effect type="outerGlow">
              <Option type="Map">
                <Option value="0" name="blend_mode" type="QString" />
                <Option value="2.645" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="69,116,40,255,rgb:0.2705882,0.454902,0.1568627,1" name="color1" type="QString" />
                <Option value="188,220,60,255,rgb:0.7372549,0.8627451,0.2352941,1" name="color2" type="QString" />
                <Option value="0" name="color_type" type="QString" />
                <Option value="ccw" name="direction" type="QString" />
                <Option value="0" name="discrete" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="0" name="enabled" type="QString" />
                <Option value="0.5" name="opacity" type="QString" />
                <Option value="gradient" name="rampType" type="QString" />
                <Option value="255,255,255,255,rgb:1,1,1,1" name="single_color" type="QString" />
                <Option value="rgb" name="spec" type="QString" />
                <Option value="2" name="spread" type="QString" />
                <Option value="MM" name="spread_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="spread_unit_scale" type="QString" />
              </Option>
            </effect>
            <effect type="drawSource">
              <Option type="Map">
                <Option value="0" name="blend_mode" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="1" name="enabled" type="QString" />
                <Option value="1" name="opacity" type="QString" />
              </Option>
            </effect>
            <effect type="innerShadow">
              <Option type="Map">
                <Option value="13" name="blend_mode" type="QString" />
                <Option value="2.645" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="0,0,0,255,rgb:0,0,0,1" name="color" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="0" name="enabled" type="QString" />
                <Option value="135" name="offset_angle" type="QString" />
                <Option value="2" name="offset_distance" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="offset_unit_scale" type="QString" />
                <Option value="1" name="opacity" type="QString" />
              </Option>
            </effect>
            <effect type="innerGlow">
              <Option type="Map">
                <Option value="0" name="blend_mode" type="QString" />
                <Option value="2.645" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="69,116,40,255,rgb:0.2705882,0.454902,0.1568627,1" name="color1" type="QString" />
                <Option value="188,220,60,255,rgb:0.7372549,0.8627451,0.2352941,1" name="color2" type="QString" />
                <Option value="0" name="color_type" type="QString" />
                <Option value="ccw" name="direction" type="QString" />
                <Option value="0" name="discrete" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="0" name="enabled" type="QString" />
                <Option value="0.5" name="opacity" type="QString" />
                <Option value="gradient" name="rampType" type="QString" />
                <Option value="255,255,255,255,rgb:1,1,1,1" name="single_color" type="QString" />
                <Option value="rgb" name="spec" type="QString" />
                <Option value="2" name="spread" type="QString" />
                <Option value="MM" name="spread_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="spread_unit_scale" type="QString" />
              </Option>
            </effect>
          </effect>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &lt;= 2250" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
        </layer>
        <layer id="{7d7270ad-b05d-428f-867c-5b46ac36a516}" enabled="1" pass="0" locked="0" class="SimpleFill">
          <Option type="Map">
            <Option value="3x:0,0,0,0,0,0" name="border_width_map_unit_scale" type="QString" />
            <Option value="114,155,111,255,rgb:0.4470588,0.6078431,0.4352941,1" name="color" type="QString" />
            <Option value="bevel" name="joinstyle" type="QString" />
            <Option value="0,0" name="offset" type="QString" />
            <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="216,207,228,255,rgb:0.8470588,0.8117647,0.8941176,1" name="outline_color" type="QString" />
            <Option value="solid" name="outline_style" type="QString" />
            <Option value="0.15" name="outline_width" type="QString" />
            <Option value="MM" name="outline_width_unit" type="QString" />
            <Option value="solid" name="style" type="QString" />
          </Option>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &gt;= 2250 AND @map_scale &lt;= 145000" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
                <Option name="fillColor" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="CASE&#13;&#10;  WHEN @map_scale &gt; 9000 THEN '#E8E4ED'&#13;&#10;  WHEN @map_scale &gt; 4500 THEN '#E8E4ED'&#13;&#10;  ELSE '#E5E3E8'&#13;&#10;END" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
                <Option name="outlineStyle" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="CASE&#13;&#10;  WHEN @map_scale &gt; 4500 THEN 'no'&#13;&#10;  ELSE 'solid'&#13;&#10;END" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
        </layer>
      </symbol>
      <symbol is_animated="0" frame_rate="10" alpha="1" force_rhr="0" name="3" type="fill" clip_to_extent="1">
        <data_defined_properties>
          <Option type="Map">
            <Option value="" name="name" type="QString" />
            <Option name="properties" />
            <Option value="collection" name="type" type="QString" />
          </Option>
        </data_defined_properties>
        <layer id="{31db81f0-36e0-4e46-8501-7a988598cdc7}" enabled="1" pass="0" locked="0" class="SimpleFill">
          <Option type="Map">
            <Option value="3x:0,0,0,0,0,0" name="border_width_map_unit_scale" type="QString" />
            <Option value="229,229,225,255,rgb:0.8980392,0.8980392,0.8823529,1" name="color" type="QString" />
            <Option value="bevel" name="joinstyle" type="QString" />
            <Option value="0,0" name="offset" type="QString" />
            <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="201,201,195,255,rgb:0.7882353,0.7882353,0.7647059,1" name="outline_color" type="QString" />
            <Option value="solid" name="outline_style" type="QString" />
            <Option value="0.26" name="outline_width" type="QString" />
            <Option value="MM" name="outline_width_unit" type="QString" />
            <Option value="solid" name="style" type="QString" />
          </Option>
          <effect enabled="1" type="effectStack">
            <effect type="dropShadow">
              <Option type="Map">
                <Option value="13" name="blend_mode" type="QString" />
                <Option value="1.6" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="176,156,157,255,rgb:0.6901961,0.6117647,0.6156863,1" name="color" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="1" name="enabled" type="QString" />
                <Option value="120" name="offset_angle" type="QString" />
                <Option value="1" name="offset_distance" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="offset_unit_scale" type="QString" />
                <Option value="1" name="opacity" type="QString" />
              </Option>
            </effect>
            <effect type="outerGlow">
              <Option type="Map">
                <Option value="0" name="blend_mode" type="QString" />
                <Option value="2.645" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="69,116,40,255,rgb:0.2705882,0.454902,0.1568627,1" name="color1" type="QString" />
                <Option value="188,220,60,255,rgb:0.7372549,0.8627451,0.2352941,1" name="color2" type="QString" />
                <Option value="0" name="color_type" type="QString" />
                <Option value="ccw" name="direction" type="QString" />
                <Option value="0" name="discrete" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="0" name="enabled" type="QString" />
                <Option value="0.5" name="opacity" type="QString" />
                <Option value="gradient" name="rampType" type="QString" />
                <Option value="255,255,255,255,rgb:1,1,1,1" name="single_color" type="QString" />
                <Option value="rgb" name="spec" type="QString" />
                <Option value="2" name="spread" type="QString" />
                <Option value="MM" name="spread_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="spread_unit_scale" type="QString" />
              </Option>
            </effect>
            <effect type="drawSource">
              <Option type="Map">
                <Option value="0" name="blend_mode" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="1" name="enabled" type="QString" />
                <Option value="1" name="opacity" type="QString" />
              </Option>
            </effect>
            <effect type="innerShadow">
              <Option type="Map">
                <Option value="13" name="blend_mode" type="QString" />
                <Option value="2.645" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="0,0,0,255,rgb:0,0,0,1" name="color" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="0" name="enabled" type="QString" />
                <Option value="135" name="offset_angle" type="QString" />
                <Option value="2" name="offset_distance" type="QString" />
                <Option value="MM" name="offset_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="offset_unit_scale" type="QString" />
                <Option value="1" name="opacity" type="QString" />
              </Option>
            </effect>
            <effect type="innerGlow">
              <Option type="Map">
                <Option value="0" name="blend_mode" type="QString" />
                <Option value="2.645" name="blur_level" type="QString" />
                <Option value="MM" name="blur_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
                <Option value="69,116,40,255,rgb:0.2705882,0.454902,0.1568627,1" name="color1" type="QString" />
                <Option value="188,220,60,255,rgb:0.7372549,0.8627451,0.2352941,1" name="color2" type="QString" />
                <Option value="0" name="color_type" type="QString" />
                <Option value="ccw" name="direction" type="QString" />
                <Option value="0" name="discrete" type="QString" />
                <Option value="2" name="draw_mode" type="QString" />
                <Option value="0" name="enabled" type="QString" />
                <Option value="0.5" name="opacity" type="QString" />
                <Option value="gradient" name="rampType" type="QString" />
                <Option value="255,255,255,255,rgb:1,1,1,1" name="single_color" type="QString" />
                <Option value="rgb" name="spec" type="QString" />
                <Option value="2" name="spread" type="QString" />
                <Option value="MM" name="spread_unit" type="QString" />
                <Option value="3x:0,0,0,0,0,0" name="spread_unit_scale" type="QString" />
              </Option>
            </effect>
          </effect>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &lt;= 2250" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
        </layer>
        <layer id="{7d7270ad-b05d-428f-867c-5b46ac36a516}" enabled="1" pass="0" locked="0" class="SimpleFill">
          <Option type="Map">
            <Option value="3x:0,0,0,0,0,0" name="border_width_map_unit_scale" type="QString" />
            <Option value="114,155,111,255,rgb:0.4470588,0.6078431,0.4352941,1" name="color" type="QString" />
            <Option value="bevel" name="joinstyle" type="QString" />
            <Option value="0,0" name="offset" type="QString" />
            <Option value="3x:0,0,0,0,0,0" name="offset_map_unit_scale" type="QString" />
            <Option value="MM" name="offset_unit" type="QString" />
            <Option value="201,201,195,255,rgb:0.7882353,0.7882353,0.7647059,1" name="outline_color" type="QString" />
            <Option value="solid" name="outline_style" type="QString" />
            <Option value="0.15" name="outline_width" type="QString" />
            <Option value="MM" name="outline_width_unit" type="QString" />
            <Option value="solid" name="style" type="QString" />
          </Option>
          <data_defined_properties>
            <Option type="Map">
              <Option value="" name="name" type="QString" />
              <Option name="properties" type="Map">
                <Option name="enabled" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="@map_scale &gt;= 2250 AND @map_scale &lt;= 145000" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
                <Option name="fillColor" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="CASE&#13;&#10;  WHEN @map_scale &gt; 9000 THEN '#EAE9E5'&#13;&#10;  WHEN @map_scale &gt; 4500 THEN '#E8E7E3'&#13;&#10;  ELSE '#E5E5E1'&#13;&#10;END" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
                <Option name="outlineStyle" type="Map">
                  <Option value="true" name="active" type="bool" />
                  <Option value="CASE&#13;&#10;  WHEN @map_scale &gt; 4500 THEN 'no'&#13;&#10;  ELSE 'solid'&#13;&#10;END" name="expression" type="QString" />
                  <Option value="3" name="type" type="int" />
                </Option>
              </Option>
              <Option value="collection" name="type" type="QString" />
            </Option>
          </data_defined_properties>
        </layer>
      </symbol>
    </symbols>
    <data-defined-properties>
      <Option type="Map">
        <Option value="" name="name" type="QString" />
        <Option name="properties" />
        <Option value="collection" name="type" type="QString" />
      </Option>
    </data-defined-properties>
    <effect enabled="0" type="effectStack">
      <effect type="dropShadow">
        <Option type="Map">
          <Option value="13" name="blend_mode" type="QString" />
          <Option value="0.4" name="blur_level" type="QString" />
          <Option value="MM" name="blur_unit" type="QString" />
          <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
          <Option value="0,0,0,255,rgb:0,0,0,1" name="color" type="QString" />
          <Option value="2" name="draw_mode" type="QString" />
          <Option value="1" name="enabled" type="QString" />
          <Option value="135" name="offset_angle" type="QString" />
          <Option value="1.2" name="offset_distance" type="QString" />
          <Option value="MM" name="offset_unit" type="QString" />
          <Option value="3x:0,0,0,0,0,0" name="offset_unit_scale" type="QString" />
          <Option value="0.295" name="opacity" type="QString" />
        </Option>
      </effect>
      <effect type="outerGlow">
        <Option type="Map">
          <Option value="0" name="blend_mode" type="QString" />
          <Option value="2.645" name="blur_level" type="QString" />
          <Option value="MM" name="blur_unit" type="QString" />
          <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
          <Option value="69,116,40,255,rgb:0.2705882,0.454902,0.1568627,1" name="color1" type="QString" />
          <Option value="188,220,60,255,rgb:0.7372549,0.8627451,0.2352941,1" name="color2" type="QString" />
          <Option value="0" name="color_type" type="QString" />
          <Option value="ccw" name="direction" type="QString" />
          <Option value="0" name="discrete" type="QString" />
          <Option value="2" name="draw_mode" type="QString" />
          <Option value="0" name="enabled" type="QString" />
          <Option value="0.5" name="opacity" type="QString" />
          <Option value="gradient" name="rampType" type="QString" />
          <Option value="255,255,255,255,rgb:1,1,1,1" name="single_color" type="QString" />
          <Option value="rgb" name="spec" type="QString" />
          <Option value="2" name="spread" type="QString" />
          <Option value="MM" name="spread_unit" type="QString" />
          <Option value="3x:0,0,0,0,0,0" name="spread_unit_scale" type="QString" />
        </Option>
      </effect>
      <effect type="drawSource">
        <Option type="Map">
          <Option value="0" name="blend_mode" type="QString" />
          <Option value="2" name="draw_mode" type="QString" />
          <Option value="1" name="enabled" type="QString" />
          <Option value="1" name="opacity" type="QString" />
        </Option>
      </effect>
      <effect type="innerShadow">
        <Option type="Map">
          <Option value="13" name="blend_mode" type="QString" />
          <Option value="2.645" name="blur_level" type="QString" />
          <Option value="MM" name="blur_unit" type="QString" />
          <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
          <Option value="0,0,0,255,rgb:0,0,0,1" name="color" type="QString" />
          <Option value="2" name="draw_mode" type="QString" />
          <Option value="0" name="enabled" type="QString" />
          <Option value="135" name="offset_angle" type="QString" />
          <Option value="2" name="offset_distance" type="QString" />
          <Option value="MM" name="offset_unit" type="QString" />
          <Option value="3x:0,0,0,0,0,0" name="offset_unit_scale" type="QString" />
          <Option value="1" name="opacity" type="QString" />
        </Option>
      </effect>
      <effect type="innerGlow">
        <Option type="Map">
          <Option value="0" name="blend_mode" type="QString" />
          <Option value="2.645" name="blur_level" type="QString" />
          <Option value="MM" name="blur_unit" type="QString" />
          <Option value="3x:0,0,0,0,0,0" name="blur_unit_scale" type="QString" />
          <Option value="69,116,40,255,rgb:0.2705882,0.454902,0.1568627,1" name="color1" type="QString" />
          <Option value="188,220,60,255,rgb:0.7372549,0.8627451,0.2352941,1" name="color2" type="QString" />
          <Option value="0" name="color_type" type="QString" />
          <Option value="ccw" name="direction" type="QString" />
          <Option value="0" name="discrete" type="QString" />
          <Option value="2" name="draw_mode" type="QString" />
          <Option value="0" name="enabled" type="QString" />
          <Option value="0.5" name="opacity" type="QString" />
          <Option value="gradient" name="rampType" type="QString" />
          <Option value="255,255,255,255,rgb:1,1,1,1" name="single_color" type="QString" />
          <Option value="rgb" name="spec" type="QString" />
          <Option value="2" name="spread" type="QString" />
          <Option value="MM" name="spread_unit" type="QString" />
          <Option value="3x:0,0,0,0,0,0" name="spread_unit_scale" type="QString" />
        </Option>
      </effect>
    </effect>
  </renderer-v2>
  <blendMode>0</blendMode>
  <featureBlendMode>0</featureBlendMode>
  <layerOpacity>1</layerOpacity>
  <layerGeometryType>2</layerGeometryType>
</qgis>