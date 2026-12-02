# Copyright 2019 Open Source Robotics Foundation, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import unittest

from superflore.generators.nix.nix_expression import NixExpression
from superflore.generators.nix.nix_expression import NixLicense

class TestNixLicense(unittest.TestCase):

    def test_known_license(self):
        l = NixLicense('GPL 3')
        self.assertEqual(l.nix_code, 'gpl3')

    def test_unknown_license(self):
        l = NixLicense("some license")
        self.assertEqual(l.nix_code, '"some-license"')

    def test_public_domain(self):
        l = NixLicense("Public Domain")
        self.assertEqual(l.nix_code, 'publicDomain')

    def test_escape_quote(self):
        l = NixLicense(r'license with "quotes" and \backslash" ');
        self.assertEqual(l.nix_code, r'"license-with-\"quotes\"-and-\\backslash"')

    def test_escape_quote(self):
        l = NixLicense('some license with the "${" sequence');
        self.assertEqual(l.nix_code, r'"some-license-with-the-\"\${\"-sequence"')


class TestNixExpression(unittest.TestCase):

    def _text(self, **kwargs):
        return NixExpression(
            name='foo', version='1.0.0-r1',
            src_url='https://example.com/foo.tar.gz', src_sha256='0' * 64,
            description='Foo', licenses=[NixLicense('BSD')],
            distro_name='rolling', build_type='ament_cmake',
            **kwargs).get_text('Example', 'BSD')

    def test_ros_exec_depends_in_passthru(self):
        text = self._text(propagated_build_inputs={'bar'},
                          ros_exec_depends={'baz', 'bar'})
        self.assertIn('  passthru.rosExecDepends = [ bar baz ];\n', text)
        self.assertIn('{ lib, buildRosPackage, fetchurl, bar, baz }:', text)

    def test_no_ros_exec_depends(self):
        self.assertNotIn('passthru', self._text())
