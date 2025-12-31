#!/usr/bin/python

# This script is used to generate luabinding glue codes.
# Android ndk version must be ndk-r16 or greater.


import sys, os, subprocess, re
from contextlib import contextmanager
import argparse

if sys.version_info.major >= 3:
    import configparser
else:
    import ConfigParser as configparser

defaultSections = [
]

def _check_ndk_root_env():
    ''' Checking the environment NDK_ROOT, which will be used for building
    '''
    try:
        NDK_ROOT = os.environ['NDK_ROOT']
    except Exception:
        print ("NDK_ROOT not defined...")
        try:
            NDK_ROOT = os.environ['NDK_ROOT']
        except Exception:
            print ("NDK_ROOT not defined. Please define NDK_ROOT or NDK_ROOT in your environment.")
            sys.exit(1)

    return NDK_ROOT

def _check_cocos_root_env():
    ''' Checking the environment COCOS_ROOT, which will be used for building
    '''

    try:
        COCOS_ROOT = os.environ['COCOS_ROOT']
    except Exception:
        print ("COCOS_ROOT not defined...")
        sys.exit(1)

    return COCOS_ROOT

def _check_tool_root_env():
    ''' Checking the environment GENERATE_BINDING_ROOT, which will be used for building
    '''

    try:
        GENERATE_BINDING_ROOT = os.environ['GENERATE_BINDING_ROOT']
    except Exception:
        print ("GENERATE_BINDING_ROOT not defined...")
        sys.exit(1)

    return GENERATE_BINDING_ROOT

def _check_python_bin_env():
    ''' Checking the environment PYTHON_BIN, which will be used for building
    '''

    try:
        PYTHON_BIN = os.environ['PYTHON_BIN']
    except Exception:
        print ("PYTHON_BIN not defined, use current python.")
        PYTHON_BIN = sys.executable

    return PYTHON_BIN


class CmdError(Exception):
    pass

@contextmanager
def _pushd(newDir):
    previousDir = os.getcwd()
    os.chdir(newDir)
    yield
    os.chdir(previousDir)

def _run_cmd(command):
    # ret = subprocess.call(command, shell=True)
    # if ret != 0:
    #     message = "Error running command"
    #     raise CmdError(message)
    return subprocess.Popen(command, stdout=subprocess.PIPE, shell=True)

def main():
    parser = argparse.ArgumentParser(description="generate_binding tool")
    parser.add_argument("--config", "-c", required=True, help="config file path")
    parser.add_argument("--target", "-t", default="spidermonkey", help="target template")
    parser.add_argument("--toolpath", "-p", required=True, help="generate_binding tool path")
    parser.add_argument("--ndkpath", "-n", required=False, help="ndk path")
    parser.add_argument("--output", "-o", required=False, help="output path")
    parser.add_argument("--filename", "-f", required=False, help="output filename")

    args = parser.parse_args()
    print("config:%s target:%s toolpath:%s ndkpath:%s output:%s filename:%s" % (args.config, args.target, args.toolpath, args.ndkpath, args.output, args.filename))

    cur_platform= '??'
    llvm_path = '??'
    if(args.ndkpath):
        ndk_root = args.ndkpath
    else:
        ndk_root = _check_ndk_root_env()
    # del the " in the path
    ndk_root = re.sub(r"\"", "", ndk_root)

    cocos_root = _check_cocos_root_env()
    # del the " in the path
    cocos_root = re.sub(r"\"", "", cocos_root)

    python_bin = _check_python_bin_env()

    projectdir = os.path.dirname(__file__)

    if args.output:
        defaultOutputDir = args.output
    else:
        defaultOutputDir = projectdir

    if args.toolpath:
        generate_binding_root = args.toolpath
    else:
        generate_binding_root = _check_tool_root_env()

    platform = sys.platform
    if platform == 'win32':
        cur_platform = 'windows'
    elif platform == 'darwin':
        cur_platform = platform
    elif 'linux' in platform:
        cur_platform = 'linux'
    else:
        print ('Your platform is not supported!')
        sys.exit(1)


    x86_llvm_path = ""
    x64_llvm_path = os.path.abspath(os.path.join(ndk_root, 'toolchains/llvm/prebuilt', '%s-%s' % (cur_platform, 'x86_64')))
    if not os.path.exists(x64_llvm_path):
        x86_llvm_path = os.path.abspath(os.path.join(ndk_root, 'toolchains/llvm/prebuilt', '%s' % (cur_platform)))
    if not os.path.exists(x86_llvm_path):
        x86_llvm_path = os.path.abspath(os.path.join(ndk_root, 'toolchains/llvm/prebuilt', '%s-%s' % (cur_platform, 'x86')))

    if os.path.isdir(x64_llvm_path):
        llvm_path = x64_llvm_path
    elif os.path.isdir(x86_llvm_path):
        llvm_path = x86_llvm_path
    else:
        print ('llvm toolchain not found!')
        print ('path: %s or path: %s are not valid! ' % (x86_llvm_path, x64_llvm_path))
        sys.exit(1)

    x86_gcc_toolchain_path = ""
    x64_gcc_toolchain_path = os.path.abspath(os.path.join(ndk_root, 'toolchains/arm-linux-androideabi-4.9/prebuilt', '%s-%s' % (cur_platform, 'x86_64')))
    if not os.path.exists(x64_gcc_toolchain_path):
        x86_gcc_toolchain_path = os.path.abspath(os.path.join(ndk_root, 'toolchains/arm-linux-androideabi-4.9/prebuilt', '%s' % (cur_platform)))
    if not os.path.exists(x86_gcc_toolchain_path):
        x86_gcc_toolchain_path = os.path.abspath(os.path.join(ndk_root, 'toolchains/arm-linux-androideabi-4.9/prebuilt', '%s-%s' % (cur_platform, 'x86')))

    if os.path.isdir(x64_gcc_toolchain_path):
        gcc_toolchain_path = x64_gcc_toolchain_path
    elif os.path.isdir(x86_gcc_toolchain_path):
        gcc_toolchain_path = x86_gcc_toolchain_path
    else:
        print ('gcc toolchain not found!')
        print ('path: %s or path: %s are not valid! ' % (x64_gcc_toolchain_path, x86_gcc_toolchain_path))
        sys.exit(1)

    cxx_generator_root = os.path.abspath(os.path.join(generate_binding_root, 'bindings-generator'))

    # save config to file
    config = configparser.ConfigParser()
    config.set('DEFAULT', 'androidndkdir', ndk_root)
    config.set('DEFAULT', 'clangllvmdir', llvm_path)
    config.set('DEFAULT', 'gcc_toolchain_dir', gcc_toolchain_path)
    config.set('DEFAULT', 'cocosdir', cocos_root)
    config.set('DEFAULT', 'search_path', ("%s;%s"%(cocos_root, projectdir)))
    config.set('DEFAULT', 'cxxgeneratordir', cxx_generator_root)
    config.set('DEFAULT', 'projectdir', projectdir)
    config.set('DEFAULT', 'extra_flags', '')

    conf_ini_file = os.path.abspath(os.path.join(os.path.dirname(__file__), 'userconf.ini'))

    print ('generating userconf.ini...')
    with open(conf_ini_file, 'w') as configfile:
      config.write(configfile)


    # set proper environment variables
    if 'linux' in platform or platform == 'darwin':
        os.putenv('LD_LIBRARY_PATH', '%s/libclang' % cxx_generator_root)
        print ('%s/libclang' % cxx_generator_root)
    if platform == 'win32':
        path_env = os.environ['PATH']
        os.putenv('PATH', r'%s;%s\libclang;%s\tools\win32;' % (path_env, cxx_generator_root, cxx_generator_root))


    try:
        target = args.target
        generator_py = '%s/generator.py' % cxx_generator_root

        def generate (cfg, directory = None, section = None, filename = None):
            if directory is None: directory = os.path.dirname(cfg)
            if section is None: section = os.path.basename(cfg)[:-4]
            if filename is None: filename = 'jsb_%s_auto' % section
            print ('!!----------Generating bindings for %s----------!!' % (section))
            command = '%s -W ignore %s %s -s %s -t %s -o %s -n %s' % (python_bin, generator_py, cfg, section, target, directory, filename)
            print ("command : %s" % (command))
            # tasks.append(_run_cmd(command))
            popen = _run_cmd(command)
            popen.communicate()
            if popen.returncode != 0:
                print ("Error: failed to generate bindings for '%s'" % (section))
                sys.exit(popen.returncode)

        generate('%s.ini' % (args.config), directory = defaultOutputDir, filename=args.filename)

        # for t in tasks:
        #     t.communicate()

        print ('----------------------------------------')
        print ('Generating javascript bindings succeeds.')
        print ('----------------------------------------')

    except Exception as e:
        if e.__class__.__name__ == 'CmdError':
            print ('-------------------------------------')
            print ('Generating javascript bindings fails.')
            print ('-------------------------------------')
            sys.exit(1)
        else:
            raise


# -------------- main --------------
if __name__ == '__main__':
    main()
